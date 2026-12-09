#!/usr/bin/env python3
"""Exact finite monotone repair after certified constant-oracle fixing.

The minimum cut optimizes this explicit repair certificate. It is not a
minimum-circuit algorithm, and explicit hard sets may be exponentially large.
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations

from verify_oracle_fixing import FixingResult, approximate_by_constants
from verify_robust_clo import Circuit, Node, Rectangle, audit, below


@dataclass(frozen=True)
class CleanupResult:
    circuit: Circuit
    fixing: FixingResult
    added_input_sources: int
    added_internal_gates: int


def exact_cleanup(
    circuit: Circuit, positive: frozenset[int], negative: frozenset[int],
    rectangles: tuple[Rectangle, ...],
) -> CleanupResult:
    """Construct an exact ordinary monotone separator with cost-weighted repair.

    Both hard sides must be nonempty and monotone-separable. Forced closures
    handle arbitrary internal comparabilities without changing the original
    promises used to audit the supplied robust CLO.
    """
    if not positive or not negative:
        raise ValueError("Exact cleanup requires two nonempty hard sides")
    width = circuit.width
    p = {u: u.bit_count() for u in positive}
    q = {v: width - v.bit_count() for v in negative}
    fixing = approximate_by_constants(circuit, p, q, rectangles, close_promises=True)
    if any(weight <= 0 for weight in (*p.values(), *q.values())):
        raise ValueError("Monotone-separated nonempty sides need positive repair costs")
    nodes = list(fixing.fixed_circuit.nodes)
    inputs = {}
    for index, node in enumerate(nodes):
        if node.kind == "input":
            inputs.setdefault(node.args[0], index)
    added_inputs = internal_gates = 0

    def input_node(bit):
        nonlocal added_inputs
        if bit not in inputs:
            nodes.append(Node("input", (bit,)))
            inputs[bit] = len(nodes) - 1
            added_inputs += 1
        return inputs[bit]

    def gate(kind, left, right):
        nonlocal internal_gates
        nodes.append(Node(kind, (left, right)))
        internal_gates += 1
        return len(nodes) - 1

    def combine(kind, children):
        if not children:
            raise RuntimeError("A repair term or clause cannot be empty")
        result = children[0]
        for child in children[1:]:
            result = gate(kind, result, child)
        return result

    root = fixing.fixed_circuit.root
    for u in sorted(fixing.cover.positive_cover):
        term = combine("and", [input_node(i) for i in range(width) if u & (1 << i)])
        root = gate("or", root, term)
    for v in sorted(fixing.cover.negative_cover):
        clause = combine("or", [input_node(i) for i in range(width) if not v & (1 << i)])
        root = gate("and", root, clause)
    repaired = Circuit(width, 0, tuple(nodes), root)
    if internal_gates != fixing.cover.cost:
        raise RuntimeError("Repair gate count does not equal the certified cut cost")
    return CleanupResult(repaired, fixing, added_inputs, internal_gates)


def check_case(circuit, positive, negative, rectangles):
    result = exact_cleanup(circuit, positive, negative, rectangles)
    exact = audit(result.circuit, positive, negative, ())
    assert exact.robust and exact.failure is None
    assert result.circuit.oracle_count == 0
    assert all(node.kind != "oracle" for node in result.circuit.nodes)
    cover = result.fixing.cover
    assert result.added_internal_gates == cover.cost
    assert result.added_input_sources <= circuit.width
    assert len(result.circuit.nodes) == len(circuit.nodes) + result.added_input_sources + cover.cost
    assert cover.cost**2 <= len(rectangles) * cover.locality
    return result


def verify_mixed_repair():
    positive, negative = frozenset({1, 14}), frozenset({8, 6})
    rectangles = (Rectangle(frozenset({1}), frozenset({8})),
                  Rectangle(frozenset({14}), frozenset({6})))
    nodes = (
        Node("input", (0,)), Node("input", (1,)), Node("input", (2,)),
        Node("oracle", (0,)), Node("and", (0, 3)), Node("and", (1, 2)),
        Node("oracle", (1,)), Node("and", (5, 6)), Node("or", (4, 7)),
    )
    circuit = Circuit(4, 2, nodes, 8)
    result = check_case(circuit, positive, negative, rectangles)
    assert result.fixing.cover.positive_cover == frozenset({1})
    assert result.fixing.cover.negative_cover == frozenset({6})
    assert result.fixing.constants == (0, 1)
    assert result.fixing.false_negatives == frozenset({1})
    assert result.fixing.false_positives == frozenset({6})
    assert result.added_internal_gates == 3 and result.added_input_sources == 1
    assert len(result.circuit.nodes) == 13
    for point in range(16):
        x = [(point >> i) & 1 for i in range(4)]
        expected = ((x[1] & x[2]) | x[0]) & (x[0] | x[3])
        assert result.circuit.values(point, ())[result.circuit.root] == expected
    return 16


def verify_small_hard_domains():
    cube = tuple(range(4))
    subsets = tuple(frozenset(x for i, x in enumerate(cube) if mask & (1 << i))
                    for mask in range(1, 1 << len(cube)))
    count = 0
    for positive in subsets:
        for negative in subsets:
            if any(below(u, v) for u in positive for v in negative):
                continue
            # This oracle-only circuit is robust for the full hard-set promise.
            circuit = Circuit(2, 1, (Node("oracle", (0,)),), 0)
            rectangles = (Rectangle(positive, negative),)
            check_case(circuit, positive, negative, rectangles)
            count += 1
    assert count == 21
    return count


def verify_guard_cleanup():
    from verify_guard_clo import build_guard_clo, coloring_counts
    count = 0
    for n, k, size in ((4, 3, 2), (5, 4, 2), (6, 4, 3), (5, 4, 4)):
        for mode in ("onto", "nonconstant"):
            clo = build_guard_clo(n, k, combinations(range(n), size),
                                  coloring_counts(n, k - 1, mode))
            circuit = Circuit(len(clo.edges), len(clo.rectangles),
                              tuple(Node(node.kind, node.data) for node in clo.circuit.nodes),
                              clo.root)
            rectangles = tuple(Rectangle(*clo.rectangles[j]) for j in range(len(clo.rectangles)))
            result = check_case(circuit, clo.positives, frozenset(clo.negative_counts), rectangles)
            if size == k:
                assert result.added_internal_gates == result.added_input_sources == 0
            count += 1
    return count


def verify_closure_cost():
    for width in range(1, 6):
        positive = frozenset(x for x in range(1 << width) if x & 1)
        negative = frozenset(x for x in range(1 << width) if not x & 1)
        rectangles = (Rectangle(frozenset({1}), frozenset({(1 << width) - 2})),)
        circuit = Circuit(width, 1, (Node("oracle", (0,)),), 0)
        result = check_case(circuit, positive, negative, rectangles)
        expected = sum(x.bit_count() for x in positive)
        assert result.fixing.cover.cost == expected
        assert expected == sum(width - x.bit_count() for x in negative)
        # The huge direct repair is not a minimum ordinary circuit: x_0 works.
        easier = Circuit(width, 0, (Node("input", (0,)),), 0)
        assert audit(easier, positive, negative, ()).robust
    return 5


def verify_rejections():
    ordinary_false = Circuit(1, 0, (Node("constant", (0,)),), 0)
    valid_oracle = Circuit(1, 1, (Node("oracle", (0,)),), 0)
    cases = (
        (ordinary_false, frozenset({1}), frozenset({0}), ()),
        (valid_oracle, frozenset(), frozenset({0}),
         (Rectangle(frozenset(), frozenset({0})),)),
        (valid_oracle, frozenset({0}), frozenset({1}),
         (Rectangle(frozenset({0}), frozenset({1})),)),
    )
    for args in cases:
        try:
            exact_cleanup(*args)
        except ValueError:
            pass
        else:
            raise AssertionError("Invalid exact-cleanup input was accepted")
    return len(cases)


def main():
    full_cube = verify_mixed_repair()
    domains = verify_small_hard_domains()
    guards = verify_guard_cleanup()
    closure_cases = verify_closure_cost()
    invalid = verify_rejections()
    print(f"exact-cleanup hard domains={domains}; actual guard DAGs={guards}; closure-cost cases={closure_cases}")
    print(f"mixed positive/negative repair: 3 internal gates + 1 input; full-cube checks={full_cube}")
    print(f"invalid construction regressions={invalid}; all repaired DAGs exactly separate their hard sets")
    print("PASS: explicit exact repair with certified cost; no minimum-circuit or unrestricted claim")


if __name__ == "__main__":
    main()
