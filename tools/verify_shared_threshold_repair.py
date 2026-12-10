#!/usr/bin/env python3
"""Shared threshold repairs versus a large literal-cost cut.

Small cases are exhaustive. Large cases construct actual DAGs but check only
explicit sample inputs and exact arithmetic, not their enormous hard domains.
"""

from fractions import Fraction
from itertools import combinations
from math import comb

from verify_oracle_cleanup import exact_cleanup
from verify_oracle_fixing import approximate_by_constants, fix_oracles
from verify_robust_clo import Circuit, Node, Rectangle, audit


class ThresholdBuilder:
    def __init__(self, width):
        if not isinstance(width, int) or width < 1:
            raise ValueError("Threshold width must be a positive integer")
        self.width = width
        self.nodes = [Node("input", (i,)) for i in range(width)]
        self.zero = self.add("constant", 0)
        self.one = self.add("constant", 1)
        self.threshold_cache = {}

    def add(self, kind, *args):
        self.nodes.append(Node(kind, tuple(args)))
        return len(self.nodes) - 1

    def combine(self, kind, children):
        children = tuple(children)
        if not children:
            return self.one if kind == "and" else self.zero
        root = children[0]
        for child in children[1:]:
            root = self.add(kind, root, child)
        return root

    def threshold(self, variables, target):
        variables = tuple(sorted(variables))
        if len(set(variables)) != len(variables) or any(not 0 <= i < self.width for i in variables):
            raise ValueError("Threshold variables must be distinct valid input coordinates")
        if target <= 0:
            return self.one
        if target > len(variables):
            return self.zero
        key = (variables, target)
        if key in self.threshold_cache:
            return self.threshold_cache[key]
        previous = [self.one] + [self.zero] * target
        for count, bit in enumerate(variables, 1):
            current = [self.one] + [self.zero] * target
            for need in range(1, min(target, count) + 1):
                term = self.add("and", bit, previous[need - 1])
                current[need] = self.add("or", previous[need], term)
            previous = current
        self.threshold_cache[key] = previous[target]
        return previous[target]

    def circuit(self, root, oracle_count=0):
        return Circuit(self.width, oracle_count, tuple(self.nodes), root)


def build_threshold_family(width, k, selected):
    selected = tuple(sorted(set(selected)))
    if not (width > k >= 2 and 1 <= len(selected) <= k - 1):
        raise ValueError("Require N>k>=2 and 1<=s<=k-1")
    if any(not isinstance(i, int) or not 0 <= i < width for i in selected):
        raise ValueError("Selected coordinates must belong to the input")
    outside = tuple(i for i in range(width) if i not in selected)

    def outer(use_oracle):
        builder = ThresholdBuilder(width)
        base = builder.combine("or", (
            builder.threshold((j for j in range(width) if j != i), k)
            for i in selected
        ))
        guard = builder.combine("and", selected)
        value = builder.add("oracle", 0) if use_oracle else builder.threshold(outside, k - len(selected))
        term = builder.add("and", guard, value)
        root = builder.add("or", base, term)
        return builder.circuit(root, int(use_oracle))

    clo, substituted = outer(True), outer(False)
    patch_builder = ThresholdBuilder(width)
    guard = patch_builder.combine("and", selected)
    residual = patch_builder.threshold(outside, k - len(selected))
    patch = patch_builder.circuit(patch_builder.add("and", guard, residual))
    direct_builder = ThresholdBuilder(width)
    direct = direct_builder.circuit(direct_builder.threshold(range(width), k))
    return clo, substituted, patch, direct


def append_positive_repair(fixed, patch):
    if fixed.width != patch.width or fixed.oracle_count or patch.oracle_count:
        raise ValueError("Shared repair requires ordinary circuits of the same width")
    nodes = list(fixed.nodes)
    inputs, constants = {}, {}
    for index, node in enumerate(nodes):
        if node.kind == "input":
            inputs.setdefault(node.args[0], index)
        elif node.kind == "constant":
            constants.setdefault(node.args[0], index)
    mapped = {}
    for index, node in enumerate(patch.nodes):
        if node.kind in {"input", "constant"}:
            lookup = inputs if node.kind == "input" else constants
            if node.args[0] not in lookup:
                nodes.append(node)
                lookup[node.args[0]] = len(nodes) - 1
            mapped[index] = lookup[node.args[0]]
        elif node.kind in {"and", "or"}:
            nodes.append(Node(node.kind, tuple(mapped[c] for c in node.args)))
            mapped[index] = len(nodes) - 1
        else:
            raise ValueError("Repair may contain only ordinary monotone nodes")
    nodes.append(Node("or", (fixed.root, mapped[patch.root])))
    return Circuit(fixed.width, 0, tuple(nodes), len(nodes) - 1)


def layer(width, weight):
    return frozenset(sum(1 << i for i in chosen) for chosen in combinations(range(width), weight))


def verify_small_case(width, k, selected):
    selected_mask = sum(1 << i for i in selected)
    size = len(selected)
    positive, negative = layer(width, k), layer(width, k - 1)
    a = frozenset(u for u in positive if u & selected_mask == selected_mask)
    b = frozenset(v for v in negative if v & selected_mask == selected_mask)
    rectangles = (Rectangle(a, b),)
    clo, substituted, patch, direct = build_threshold_family(width, k, selected)
    assert audit(clo, positive, negative, rectangles).robust
    assert len(a) == comb(width - size, k - size)
    assert len(b) == comb(width - size, k - size - 1)
    alpha, beta = Fraction(len(a), len(positive)), Fraction(len(b), len(negative))
    assert beta == Fraction(k - size, k) * alpha
    p = {u: Fraction(1, len(positive)) for u in positive}
    q = {v: Fraction(1, len(negative)) for v in negative}
    fixed = approximate_by_constants(clo, p, q, rectangles)
    assert fixed.original_locality == alpha * beta
    assert fixed.constants == (1,) and fixed.cover.cost == fixed.total_error == beta
    assert fixed.false_negatives == frozenset() and fixed.false_positives == b
    raw = exact_cleanup(clo, positive, negative, rectangles)
    cost = (k - size) * comb(width - size, k - size)
    assert raw.fixing.cover.cost == raw.added_internal_gates == cost
    assert audit(raw.circuit, positive, negative, ()).robust
    fixed_zero = fix_oracles(clo, (0,))
    zero_false_negatives = frozenset(
        u for u in positive if fixed_zero.values(u, ())[fixed_zero.root] == 0
    )
    zero_false_positives = frozenset(
        v for v in negative if fixed_zero.values(v, ())[fixed_zero.root] == 1
    )
    assert zero_false_negatives == a and zero_false_positives == frozenset()
    assert sum((p[u] for u in zero_false_negatives), Fraction()) == alpha
    shared = append_positive_repair(fixed_zero, patch)
    assert len(shared.nodes) <= len(clo.nodes) + len(patch.nodes) + 1
    assert audit(shared, positive, negative, ()).robust
    for point in range(1 << width):
        expected = int(point.bit_count() >= k)
        for ordinary in (substituted, shared, direct):
            assert ordinary.values(point, ())[ordinary.root] == expected
        patch_value = patch.values(point, ())[patch.root]
        if point in a:
            assert patch_value == 1
        if point in negative:
            assert patch_value == 0
    witness_count = 0
    for u in positive:
        for bit in range(width):
            if u & (1 << bit):
                witness = u ^ (1 << bit)
                assert witness in negative and witness.bit_count() == k - 1
                witness_count += 1
    for v in negative:
        for bit in range(width):
            if not v & (1 << bit):
                witness = v | (1 << bit)
                assert witness in positive and witness.bit_count() == k
                witness_count += 1
    print(f"threshold N={width} k={k} s={size}: locality={alpha*beta}, "
          f"literal cut={cost}, shared nodes={len(shared.nodes)}, direct nodes={len(direct.nodes)}")
    return 1 << width, witness_count


def verify_large_constructions():
    evaluations = 0
    for t in (4, 8, 16):
        width, k, selected = 4 * t, 2 * t, tuple(4 * i for i in range(t))
        clo, substituted, patch, direct = build_threshold_family(width, k, selected)
        shared = append_positive_repair(fix_oracles(clo, (0,)), patch)
        alpha = Fraction(comb(3 * t, t), comb(4 * t, 2 * t))
        locality = alpha * alpha / 2
        cost = t * comb(3 * t, t)
        assert locality <= Fraction(1, 2 ** (2 * t + 1))
        assert cost >= t * 3**t and cost > len(shared.nodes)
        bound = width + 2 * t + 3 + 2 * t * width * k
        assert len(clo.nodes) <= bound
        assert len(substituted.nodes) <= bound + 2 * (width - t) * (k - t)
        assert len(direct.nodes) <= width + 2 + 2 * width * k
        outside = tuple(i for i in range(width) if i not in selected)
        selected_mask = sum(1 << i for i in selected)
        samples = {
            0, (1 << width) - 1, (1 << (k - 1)) - 1, (1 << k) - 1,
            selected_mask,
            selected_mask | sum(1 << i for i in outside[:k - t - 1]),
            selected_mask | sum(1 << i for i in outside[:k - t]),
            sum(1 << i for i in outside[:k]),
        }
        for point in samples:
            expected = int(point.bit_count() >= k)
            for ordinary in (substituted, shared, direct):
                assert ordinary.values(point, ())[ordinary.root] == expected
            evaluations += 1
        print(f"constructed large threshold N={width}: literal cut={cost}, "
              f"shared nodes={len(shared.nodes)}, selected inputs={len(samples)}")
    return evaluations


def main():
    cases = ((4, 2, (0,)), (5, 3, (1,)), (5, 3, (0, 3)),
             (6, 3, (1, 4)), (6, 4, (0, 2)), (6, 4, (0, 2, 5)),
             (7, 4, (1, 3)), (8, 4, (0, 2)))
    cube_points = rigidity = 0
    for args in cases:
        points, witnesses = verify_small_case(*args)
        cube_points += points
        rigidity += witnesses
    large = verify_large_constructions()
    print(f"exhaustive small threshold cases={len(cases)}; cube inputs={cube_points}; omitted-literal witnesses={rigidity}")
    print(f"large constructed DAG families=3; selected large inputs={large}")
    print("PASS: exponential literal-cut cost with polynomial shared repair; threshold domains, not CLIQUE hardness")


if __name__ == "__main__":
    main()
