#!/usr/bin/env python3
"""Exact finite one-sided symmetry cleanup and robust zero-fixing checks.

The action family and hard inputs are explicit. Enumerating vertex permutations
is a finite reference implementation, not a succinct polynomial-time compiler.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations, permutations, product

from verify_clique_repair_rigidity import clique_mask, edge_list, source_domain
from verify_guard_clo import coloring_counts
from verify_oracle_fixing import fix_oracles, guard_instance
from verify_robust_clo import (
    Circuit, Node, Rectangle, audit, below, dnf_circuit, monotone_tables, validate,
)


def push(point: int, action: tuple[int, ...]) -> int:
    """Move original coordinate i to action[i]."""
    return sum(((point >> i) & 1) << target for i, target in enumerate(action))


def pull(point: int, action: tuple[int, ...]) -> int:
    """The input seen by a copy whose input i is relabeled action[i]."""
    return sum(((point >> target) & 1) << i for i, target in enumerate(action))


def vertex_actions(n: int) -> tuple[tuple[int, ...], ...]:
    edges = edge_list(n)
    edge_ids = {edge: i for i, edge in enumerate(edges)}
    return tuple(tuple(edge_ids[tuple(sorted((g[a], g[b])))] for a, b in edges)
                 for g in permutations(range(n)))


def check_actions(width, positive, negative, actions):
    """Check the finite balance and preservation actually used by the proof."""
    if not positive or not actions:
        raise ValueError("Need a nonempty positive domain and action family")
    for action in actions:
        if len(action) != width or set(action) != set(range(width)):
            raise ValueError("Every action must be a coordinate permutation")
        if frozenset(push(u, action) for u in positive) != positive:
            raise ValueError("An action does not preserve the positive domain")
        if frozenset(push(v, action) for v in negative) != negative:
            raise ValueError("An action does not preserve the negative domain")
    for u in positive:
        counts = Counter(push(u, action) for action in actions)
        if set(counts) != positive or any(count * len(positive) != len(actions)
                                         for count in counts.values()):
            raise ValueError("The action family is not uniformly transitive on positives")


def exact_cover_bound(positive_count: int, accepted_count: int) -> int:
    """Least positive B with M*(1-p)**B<1, computed without logarithms."""
    if not 1 <= accepted_count <= positive_count:
        raise ValueError("Need a nonzero acceptance count within the positive domain")
    if accepted_count == positive_count:
        return 1
    remaining_bound = Fraction(positive_count)
    miss = 1 - Fraction(accepted_count, positive_count)
    bound = 0
    while remaining_bound >= 1:
        remaining_bound *= miss
        bound += 1
    return bound


def or_permuted_copies(circuit: Circuit, actions) -> Circuit:
    """Preserve every copy's internal DAG, while merging equal input sources."""
    actions = tuple(actions)
    if circuit.oracle_count or not actions:
        raise ValueError("Need an ordinary circuit and at least one copy")
    if any(len(g) != circuit.width or set(g) != set(range(circuit.width)) for g in actions):
        raise ValueError("Every copy needs a coordinate permutation")
    nodes, sources, roots = [], {}, []
    for action in actions:
        mapping = {}
        for index, node in enumerate(circuit.nodes):
            if node.kind in {"input", "constant"}:
                label = action[node.args[0]] if node.kind == "input" else node.args[0]
                key = (node.kind, label)
                if key not in sources:
                    sources[key] = len(nodes)
                    nodes.append(Node(node.kind, (label,)))
                mapping[index] = sources[key]
            elif node.kind in {"and", "or"}:
                mapping[index] = len(nodes)
                nodes.append(Node(node.kind, tuple(mapping[child] for child in node.args)))
            else:
                raise ValueError("Only ordinary monotone nodes may be copied")
        roots.append(mapping[circuit.root])
    root = roots[0]
    for other in roots[1:]:
        nodes.append(Node("or", (root, other)))
        root = len(nodes) - 1
    return Circuit(circuit.width, 0, tuple(nodes), root)


@dataclass(frozen=True)
class SymmetryResult:
    circuit: Circuit
    actions: tuple[tuple[int, ...], ...]
    acceptance: Fraction
    cover_bound: int
    uncovered_counts: tuple[int, ...]


def symmetrize_sound(circuit, positive, negative, actions) -> SymmetryResult:
    positive, negative = frozenset(positive), frozenset(negative)
    actions = tuple(tuple(g) for g in actions)
    validate(circuit, positive, negative, ())
    check_actions(circuit.width, positive, negative, actions)
    if any(circuit.values(v, ())[circuit.root] for v in negative):
        raise ValueError("The base must reject every negative")
    accepted = frozenset(u for u in positive if circuit.values(u, ())[circuit.root])
    if not accepted:
        raise ValueError("Zero positive acceptance cannot be amplified")
    probability = Fraction(len(accepted), len(positive))
    covers = tuple(frozenset(push(u, action) for u in accepted) for action in actions)
    uncovered, chosen = set(positive), []
    counts = [len(uncovered)]
    bound = exact_cover_bound(len(positive), len(accepted))
    while uncovered:
        gains = tuple(len(uncovered & cover) for cover in covers)
        assert Fraction(sum(gains), len(actions)) == probability * len(uncovered)
        index = max(range(len(actions)), key=gains.__getitem__)
        assert gains[index] >= probability * len(uncovered) and gains[index] > 0
        chosen.append(actions[index])
        uncovered -= covers[index]
        counts.append(len(uncovered))
    assert len(chosen) <= bound
    compiled = or_permuted_copies(circuit, chosen)
    assert len(compiled.nodes) <= len(chosen) * (len(circuit.nodes) + 1) - 1
    assert sum(node.kind in {"input", "constant"} for node in compiled.nodes) <= circuit.width + 2
    return SymmetryResult(compiled, tuple(chosen), probability, bound, tuple(counts))


def positive_dnf(width: int, accepted) -> Circuit:
    """The full positive certificates, used to supply sound finite examples."""
    nodes = [Node("input", (i,)) for i in range(width)]

    def combine(kind, children):
        children = tuple(children)
        if not children:
            nodes.append(Node("constant", (int(kind == "and"),)))
            return len(nodes) - 1
        root = children[0]
        for child in children[1:]:
            nodes.append(Node(kind, (root, child)))
            root = len(nodes) - 1
        return root

    terms = [combine("and", (i for i in range(width) if u & (1 << i)))
             for u in sorted(accepted)]
    root = combine("or", terms)
    return Circuit(width, 0, tuple(nodes), root)


def verify_case(circuit, positive, negative, actions, *, whole_cube=False):
    result = symmetrize_sound(circuit, positive, negative, actions)
    compiled = result.circuit
    assert audit(compiled, frozenset(positive), frozenset(negative), ()).robust
    internal = sum(node.kind in {"and", "or"} for node in circuit.nodes)
    new_internal = sum(node.kind in {"and", "or"} for node in compiled.nodes)
    assert new_internal == len(result.actions) * internal + len(result.actions) - 1
    points = range(1 << circuit.width) if whole_cube else sorted(set(positive) | set(negative))
    checks = 0
    for point in points:
        expected = int(any(circuit.values(pull(point, action), ())[circuit.root]
                           for action in result.actions))
        assert compiled.values(point, ())[compiled.root] == expected
        checks += 1
    for action in result.actions:
        one_copy = or_permuted_copies(circuit, (action,))
        for point in set(positive) | set(negative):
            assert one_copy.values(push(point, action), ())[one_copy.root] == circuit.values(point, ())[circuit.root]
    if result.acceptance == 1:
        assert len(result.actions) == 1 and len(compiled.nodes) <= len(circuit.nodes)
    return result, checks


def verify_small_truth_tables():
    cases = comparisons = zero_cases = 0
    actions = tuple(permutations(range(3)))
    domains = ((frozenset({1, 2, 4}), frozenset({0})),
               (frozenset({3, 5, 6}), frozenset({1, 2, 4})))
    for positive, negative in domains:
        for table in monotone_tables(3):
            if any((table >> v) & 1 for v in negative):
                continue
            circuit = dnf_circuit(3, 0, table)
            if not any((table >> u) & 1 for u in positive):
                try:
                    symmetrize_sound(circuit, positive, negative, actions)
                except ValueError as error:
                    assert "Zero positive" in str(error)
                else:
                    raise AssertionError("A zero-acceptance base was amplified")
                zero_cases += 1
                continue
            _, checked = verify_case(circuit, positive, negative, actions, whole_cube=True)
            cases += 1
            comparisons += checked

    # Internal gate 4 is deliberately shared by both branches.
    shared = Circuit(4, 0, (
        Node("input", (0,)), Node("input", (1,)), Node("input", (2,)), Node("input", (3,)),
        Node("or", (0, 1)), Node("and", (4, 2)), Node("and", (4, 3)), Node("or", (5, 6)),
    ), 7)
    positive = frozenset(sum(1 << i for i in pair) for pair in combinations(range(4), 2))
    _, checked = verify_case(shared, positive, frozenset({1, 2, 4, 8}),
                            tuple(permutations(range(4))), whole_cube=True)
    return cases + 1, comparisons + checked, zero_cases


def verify_union_bound():
    positive = frozenset({1, 2, 4})
    actions = tuple(permutations(range(3)))
    tuples_checked = 0
    for accepted in (frozenset({1}), frozenset({1, 4}), positive):
        p = Fraction(len(accepted), len(positive))
        bound = exact_cover_bound(len(positive), len(accepted))
        misses = 0
        for chosen in product(actions, repeat=bound):
            covered = frozenset(push(u, action) for u in accepted for action in chosen)
            misses += int(covered != positive)
            tuples_checked += 1
        failure_probability = Fraction(misses, len(actions) ** bound)
        assert failure_probability <= len(positive) * (1 - p) ** bound < 1
    rational_cases = 0
    for total in range(1, 21):
        for accepted in range(1, total + 1):
            bound = exact_cover_bound(total, accepted)
            miss = 1 - Fraction(accepted, total)
            assert total * miss**bound < 1
            if bound > 1:
                assert total * miss**(bound - 1) >= 1
            rational_cases += 1
    return tuples_checked, rational_cases


def verify_clique_families():
    cases = full_cube = hard_points = 0
    for n, k in ((4, 3), (5, 3), (5, 4), (6, 4)):
        positive_dict, negative = source_domain(n, k)
        positive = frozenset(positive_dict)
        ordered = sorted(positive)
        actions = vertex_actions(n)
        if n == 4:
            families = [frozenset(u for i, u in enumerate(ordered) if bits & (1 << i))
                        for bits in range(1, 1 << len(positive))]
        else:
            families = [frozenset({ordered[0]}), frozenset(ordered[::2]),
                        positive - {ordered[-1]}, positive]
        for accepted in families:
            circuit = positive_dnf(len(edge_list(n)), accepted)
            result, checked = verify_case(circuit, positive, negative, actions, whole_cube=n <= 5)
            assert result.acceptance == Fraction(len(accepted), len(positive))
            if n <= 5:
                full_cube += checked
                for point in range(1 << circuit.width):
                    assert result.circuit.values(point, ())[result.circuit.root] == int(any(below(u, point) for u in positive))
            else:
                hard_points += checked
            cases += 1
    return cases, full_cube, hard_points


def verify_zero_fixing():
    cases = amplified = zero_cases = 0
    for n, k, mode in ((4, 3, "onto"), (5, 4, "onto"), (5, 4, "nonconstant")):
        positive = frozenset(clique_mask(n, vertices) for vertices in combinations(range(n), k))
        negative = frozenset(coloring_counts(n, k - 1, mode))
        ordered = sorted(positive)
        actions = vertex_actions(n)
        families = ([frozenset(u for i, u in enumerate(ordered) if bits & (1 << i))
                     for bits in range(1 << len(positive))] if n == 4 else
                    [frozenset({ordered[0]}), positive - {ordered[-1]}])
        for accepted in families:
            base = positive_dnf(len(edge_list(n)), accepted)
            nodes = list(base.nodes)
            oracle_node = len(nodes)
            nodes.append(Node("oracle", (0,)))
            nodes.append(Node("or", (base.root, oracle_node)))
            clo = Circuit(base.width, 1, tuple(nodes), len(nodes) - 1)
            rectangles = (Rectangle(positive - accepted, negative),)
            assert audit(clo, positive, negative, rectangles).robust
            fixed = fix_oracles(clo, (0,))
            actual = frozenset(u for u in positive if fixed.values(u, ())[fixed.root])
            assert actual == accepted
            assert all(fixed.values(v, ())[fixed.root] == 0 for v in negative)
            kappa = Fraction(len(rectangles[0].positive), len(positive))
            assert Fraction(len(actual), len(positive)) == 1 - kappa
            if actual:
                result = symmetrize_sound(fixed, positive, negative, actions)
                assert audit(result.circuit, positive, negative, ()).robust
                amplified += 1
            else:
                assert kappa == 1
                zero_cases += 1
            cases += 1

    for n, k, size in ((4, 3, 2), (5, 4, 3)):
        clo, p, q, rectangles = guard_instance(n, k, combinations(range(n), size))
        positive, negative = frozenset(p), frozenset(q)
        assert audit(clo, positive, negative, rectangles).robust
        fixed = fix_oracles(clo, (0,) * len(rectangles))
        assert frozenset().union(*(r.positive for r in rectangles)) == positive
        assert all(fixed.values(x, ())[fixed.root] == 0 for x in positive | negative)
        zero_cases += 1
        cases += 1

    # Coverage needs forced positive closure without the antichain hypothesis.
    positive, negative = frozenset({1, 3}), frozenset({0})
    clo = Circuit(2, 1, (Node("oracle", (0,)),), 0)
    rectangles = (Rectangle(frozenset({1}), negative),)
    assert audit(clo, positive, negative, rectangles).robust
    fixed = fix_oracles(clo, (0,))
    assert not any(fixed.values(u, ())[fixed.root] for u in positive)
    assert Fraction(len(rectangles[0].positive), len(positive)) == Fraction(1, 2)
    forced = frozenset(u for u in positive if any(below(a, u) for a in rectangles[0].positive))
    assert forced == positive
    return cases, amplified, zero_cases, 1


def verify_invalid():
    positive, negative = frozenset({1, 2, 4}), frozenset({0})
    base = Circuit(3, 0, (Node("input", (0,)),), 0)
    actions = tuple(permutations(range(3)))
    requests = (
        lambda: symmetrize_sound(Circuit(3, 0, (Node("constant", (0,)),), 0), positive, negative, actions),
        lambda: symmetrize_sound(Circuit(3, 0, (Node("constant", (1,)),), 0), positive, negative, actions),
        lambda: symmetrize_sound(base, positive, negative, ((0, 0, 2),)),
        lambda: symmetrize_sound(base, positive, negative, ((0, 1, 2),)),
        lambda: symmetrize_sound(base, positive, frozenset({3}), actions),
        lambda: symmetrize_sound(base, frozenset(), negative, actions),
        lambda: symmetrize_sound(base, positive, negative, ()),
        lambda: symmetrize_sound(Circuit(3, 1, (Node("oracle", (0,)),), 0), positive, negative, actions),
    )
    for request in requests:
        try:
            request()
        except ValueError:
            pass
        else:
            raise AssertionError("An invalid symmetry-cleanup request was accepted")
    return len(requests)


def main():
    small, cubes, zeros = verify_small_truth_tables()
    tuples_checked, rational_cases = verify_union_bound()
    cliques, clique_cubes, clique_hard = verify_clique_families()
    clos, amplified, zero_fixes, closure = verify_zero_fixing()
    invalid = verify_invalid()
    print(f"small monotone/shared-DAG cases={small}; all-cube evaluations={cubes}; zero-acceptance cases rejected={zeros}")
    print(f"exhaustive random-permutation tuples={tuples_checked}; exact rational stopping cases={rational_cases}")
    print(f"sound CLIQUE bases={cliques}; full-cube evaluations={clique_cubes}; additional hard-input evaluations={clique_hard}")
    print(f"robust zero-fixing examples={clos}; amplified={amplified}; zero-acceptance boundaries={zero_fixes}; closure counterexamples={closure}")
    print(f"invalid cleanup requests rejected={invalid}")
    print("PASS: one-sided symmetry cleanup and positive-promise coverage; no generic two-sided or unrestricted compiler claim")


if __name__ == "__main__":
    main()
