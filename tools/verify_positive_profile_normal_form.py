#!/usr/bin/env python3
"""Normalize an explicitly supplied robust CLO by realized positive profiles.

The hard sides must be separately antichains. All weights are exact and retain
their supplied mass. The constructor preserves the rectangle union by inclusion,
builds an actual binary monotone DAG, and never assumes related oracle choices.
This is an explicit finite transformation, not a polynomial succinct compiler.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations, product
from math import comb
from typing import Mapping

from verify_oracle_fixing import (
    finite_weights, fix_oracles, guard_instance, is_antichain, product_mass,
    sharp_instance,
)
from verify_robust_clo import (
    Circuit, Node, Rectangle, all_subsets, audit, below, dnf_circuit,
    monotone_tables,
)


@dataclass(frozen=True)
class PositiveProfile:
    # Indices refer to the pruned/reindexed circuit. The enclosing result also
    # supplies their original indices in used_oracle_indices.
    profile: frozenset[int]
    constants: tuple[int, ...]
    positive: frozenset[int]
    negative: frozenset[int]
    guard: Circuit
    positive_mass: Fraction
    negative_mass: Fraction


@dataclass(frozen=True)
class ProfileNormalization:
    circuit: Circuit
    rectangles: tuple[Rectangle, ...]
    cells: tuple[PositiveProfile, ...]
    pruned_circuit: Circuit
    used_oracle_indices: tuple[int, ...]
    used_rectangles: tuple[Rectangle, ...]
    original_locality: Fraction
    used_locality: Fraction
    locality: Fraction
    original_size: int

    @property
    def profile_count(self) -> int:
        return len(self.cells)

    @property
    def size_bound(self) -> int:
        return self.profile_count * (self.original_size + 3) - 1

    @property
    def used_size_bound(self) -> int:
        return self.profile_count * (len(self.pruned_circuit.nodes) + 3) - 1


def prune_used_oracles(
    circuit: Circuit, rectangles: tuple[Rectangle, ...],
) -> tuple[Circuit, tuple[Rectangle, ...], tuple[int, ...]]:
    """Keep the output's ancestors, preserve DAG sharing, reindex used oracles.

    The caller must validate the supplied circuit and promises first. Used means
    syntactically reachable from the output; no hard-domain minimization occurs.
    """
    needed, pending = set(), [circuit.root]
    while pending:
        current = pending.pop()
        if current in needed:
            continue
        needed.add(current)
        node = circuit.nodes[current]
        if node.kind in {"and", "or"}:
            pending.extend(node.args)
    indices = tuple(sorted({circuit.nodes[i].args[0] for i in needed
                            if circuit.nodes[i].kind == "oracle"}))
    oracle_map = {old: new for new, old in enumerate(indices)}
    node_map = {old: new for new, old in enumerate(sorted(needed))}
    nodes = []
    for old in sorted(needed):
        node = circuit.nodes[old]
        if node.kind in {"and", "or"}:
            node = Node(node.kind, tuple(node_map[child] for child in node.args))
        elif node.kind == "oracle":
            node = Node("oracle", (oracle_map[node.args[0]],))
        nodes.append(node)
    pruned = Circuit(circuit.width, len(indices), tuple(nodes), node_map[circuit.root])
    return pruned, tuple(rectangles[j] for j in indices), indices


def guard_oracle_dag(cells: tuple[PositiveProfile, ...]) -> Circuit:
    """Build OR_J(guard_J AND z_J), sharing equal ordinary/constant sources.

    Each fixed guard is copied as a DAG, not unfolded into a formula. New oracle
    sources are independent and occur exactly once. Internal nodes are retained
    within each copy, so the reported source-inclusive bound is conservative.
    """
    if not cells:
        raise ValueError("A nonempty positive domain must realize a profile")
    width = cells[0].guard.width
    nodes: list[Node] = []
    sources: dict[Node, int] = {}

    def source(node: Node) -> int:
        if node not in sources:
            sources[node] = len(nodes)
            nodes.append(node)
        return sources[node]

    def gate(kind: str, first: int, second: int) -> int:
        nodes.append(Node(kind, (first, second)))
        return len(nodes) - 1

    terms = []
    for j, cell in enumerate(cells):
        if cell.guard.oracle_count or cell.guard.width != width:
            raise ValueError("Guards must be ordinary circuits on one input cube")
        mapping = {}
        for i, node in enumerate(cell.guard.nodes):
            if node.kind in {"input", "constant"}:
                mapping[i] = source(node)
            else:
                mapping[i] = gate(node.kind, *(mapping[a] for a in node.args))
        oracle = source(Node("oracle", (j,)))
        terms.append(gate("and", mapping[cell.guard.root], oracle))
    root = terms[0]
    for term in terms[1:]:
        root = gate("or", root, term)
    return Circuit(width, len(cells), tuple(nodes), root)


def normalize_positive_profiles(
    circuit: Circuit,
    positive_weights: Mapping[int, int | Fraction],
    negative_weights: Mapping[int, int | Fraction],
    rectangles: tuple[Rectangle, ...],
) -> ProfileNormalization:
    """Normalize a supplied robust CLO on nonempty separate antichains.

    Dictionary keys specify all hard inputs, including zero-mass points. Weights
    may be unnormalized nonnegative rational masses. Exact robustness and input
    validation precede construction; dead oracle promises are then removed.
    """
    p, q = finite_weights(positive_weights), finite_weights(negative_weights)
    positive, negative = frozenset(p), frozenset(q)
    if not positive or not negative:
        raise ValueError("Both explicit hard sides must be nonempty")
    if not is_antichain(positive) or not is_antichain(negative):
        raise ValueError("Positive-profile normalization requires separate antichains")
    if not audit(circuit, positive, negative, rectangles).robust:
        raise ValueError("The supplied CLO is not robust on its hard domain")
    pruned, used_rectangles, used_indices = prune_used_oracles(circuit, rectangles)
    groups: dict[tuple[int, ...], set[int]] = {}
    for u in sorted(positive):
        constants = tuple(int(u in rectangle.positive) for rectangle in used_rectangles)
        groups.setdefault(constants, set()).add(u)
    cells = []
    for constants, points in sorted(groups.items()):
        guard = fix_oracles(pruned, constants)
        accepted = frozenset(v for v in negative if guard.values(v, ())[guard.root])
        cells.append(PositiveProfile(
            frozenset(j for j, value in enumerate(constants) if value), constants,
            frozenset(points), accepted, guard,
            sum((p[u] for u in points), Fraction()),
            sum((q[v] for v in accepted), Fraction()),
        ))
    cells = tuple(cells)
    normalized_rectangles = tuple(Rectangle(cell.positive, cell.negative) for cell in cells)
    return ProfileNormalization(
        guard_oracle_dag(cells), normalized_rectangles, cells, pruned, used_indices,
        used_rectangles, product_mass(p, q, rectangles),
        product_mass(p, q, used_rectangles),
        sum((cell.positive_mass * cell.negative_mass for cell in cells), Fraction()),
        len(circuit.nodes),
    )


def rectangle_pairs(rectangles: tuple[Rectangle, ...]) -> frozenset[tuple[int, int]]:
    return frozenset((u, v) for rectangle in rectangles
                     for u in rectangle.positive for v in rectangle.negative)


def check_normalization(circuit, p, q, rectangles, result) -> int:
    """Independent semantic, pairwise containment, size, and DAG checks."""
    positive, negative = frozenset(p), frozenset(q)
    assert audit(result.pruned_circuit, positive, negative, result.used_rectangles).robust
    assert audit(result.circuit, positive, negative, result.rectangles).robust
    assert result.profile_count == len(result.rectangles) == result.circuit.oracle_count
    assert set().union(*(cell.positive for cell in result.cells)) == positive
    assert sum(len(cell.positive) for cell in result.cells) == len(positive)
    assert result.used_oracle_indices == tuple(sorted(result.used_oracle_indices))
    assert len(result.used_oracle_indices) <= len(result.pruned_circuit.nodes)
    original_pairs, used_pairs = rectangle_pairs(rectangles), rectangle_pairs(result.used_rectangles)
    new_pairs = rectangle_pairs(result.rectangles)
    assert new_pairs <= used_pairs <= original_pairs
    pair_checks = 0
    for cell in result.cells:
        assert cell.profile == frozenset(j for j, bit in enumerate(cell.constants) if bit)
        promised_negative = set().union(*(result.used_rectangles[j].negative
                                         for j in cell.profile))
        assert cell.negative <= promised_negative
        assert cell.positive_mass == sum((p[u] for u in cell.positive), Fraction())
        assert cell.negative_mass == sum((q[v] for v in cell.negative), Fraction())
        for u in cell.positive:
            assert cell.guard.values(u, ())[cell.guard.root] == 1
            observed = frozenset(j for j, r in enumerate(result.used_rectangles) if u in r.positive)
            assert observed == cell.profile
            for v in cell.negative:
                assert any(u in r.positive and v in r.negative for r in result.used_rectangles)
                pair_checks += 1
        assert cell.negative == frozenset(v for v in negative
                                          if cell.guard.values(v, ())[cell.guard.root])
        if not cell.profile:
            assert not cell.negative
    assert result.locality == product_mass(p, q, result.rectangles)
    assert result.locality <= result.used_locality <= result.original_locality
    assert len(result.circuit.nodes) <= result.used_size_bound <= result.size_bound
    ordinary_sources = [node for node in result.circuit.nodes if node.kind in {"input", "constant"}]
    assert len(ordinary_sources) == len(set(ordinary_sources))
    oracle_indices = [node.args[0] for node in result.circuit.nodes if node.kind == "oracle"]
    assert sorted(oracle_indices) == list(range(result.profile_count))
    assert len(ordinary_sources) <= circuit.width + 2
    r = len(result.used_oracle_indices)
    d = max(map(len, (cell.profile for cell in result.cells)))
    assert result.profile_count <= sum(comb(r, i) for i in range(d + 1))
    return pair_checks


def enumerate_oracle_functions(circuit, positive, negative, rectangles, tables) -> int:
    """Directly evaluate every independent admissible full-cube interpretation."""
    allowed = [[f for f in tables
                if all((f >> u) & 1 for u in r.positive)
                and all(not ((f >> v) & 1) for v in r.negative)] for r in rectangles]
    assert all(allowed)
    choices = 0
    for functions in product(*allowed):
        choices += 1
        for points, expected in ((positive, 1), (negative, 0)):
            for point in points:
                ys = tuple((f >> point) & 1 for f in functions)
                assert circuit.values(point, ys)[circuit.root] == expected
    return choices


def verify_exhaustive_small() -> tuple[int, int, int, int]:
    positive, negative = frozenset({1, 2}), frozenset({0})
    p, q = {1: Fraction(2, 5), 2: Fraction(3, 5)}, {0: Fraction(1)}
    promises = tuple(Rectangle(a, b) for a in all_subsets(positive) for b in all_subsets(negative))
    oracle_tables = monotone_tables(2)
    candidates = robust = assignments = pairs = 0
    for oracle_count in (1, 2):
        circuits = [dnf_circuit(2, oracle_count, table) for table in monotone_tables(2 + oracle_count)]
        for rectangles in product(promises, repeat=oracle_count):
            for circuit in circuits:
                candidates += 1
                if not audit(circuit, positive, negative, rectangles).robust:
                    continue
                result = normalize_positive_profiles(circuit, p, q, rectangles)
                pairs += check_normalization(circuit, p, q, rectangles, result)
                assignments += enumerate_oracle_functions(
                    result.circuit, positive, negative, result.rectangles, oracle_tables)
                robust += 1
    return candidates, robust, assignments, pairs


def shared_dag_instance():
    """Mixed overlapping profiles, shared gates, and unreachable oracle sources."""
    positive = {i: (1 << i) | (1 << 4) for i in range(4)}
    negative = {i: (1 << i) | (1 << 5) for i in range(4)}
    p = {positive[i]: Fraction(i + 1, 10) for i in range(4)}
    q = {negative[i]: Fraction(4 - i, 10) for i in range(4)}
    rectangles = (
        Rectangle(frozenset({positive[1], positive[2]}), frozenset({negative[1]})),
        Rectangle(frozenset(p), frozenset(q)),  # unused; original locality becomes 1
        Rectangle(frozenset({positive[2], positive[3]}), frozenset({negative[2], negative[3]})),
        Rectangle(frozenset({positive[0]}), frozenset({negative[0]})),  # no source
        Rectangle(frozenset({positive[3]}), frozenset({negative[3]})),
        Rectangle(frozenset({positive[1], positive[3]}), frozenset(q)),  # no source
    )
    nodes = [Node("input", (i,)) for i in range(6)]
    nodes += [Node("oracle", (j,)) for j in (0, 2, 4, 1)]
    nodes += [Node("constant", (1,)), Node("and", (0, 4)), Node("and", (1, 6)),
              Node("and", (2, 6)), Node("and", (13, 7)), Node("and", (3, 7)),
              Node("and", (15, 8)), Node("or", (11, 12)), Node("or", (17, 14)),
              Node("or", (18, 16)), Node("and", (19, 4)), Node("or", (19, 20)),
              Node("and", (5, 9)), Node("input", (4,))]
    return Circuit(6, 6, tuple(nodes), 21), p, q, rectangles


def verify_shared_dag() -> tuple[int, int]:
    circuit, p, q, rectangles = shared_dag_instance()
    result = normalize_positive_profiles(circuit, p, q, rectangles)
    pairs = check_normalization(circuit, p, q, rectangles, result)
    assert result.used_oracle_indices == (0, 2, 4)
    assert result.profile_count == 4
    assert result.original_locality == 1
    assert result.used_locality == Fraction(9, 25)
    assert result.locality == Fraction(1, 4)
    assert len(result.pruned_circuit.nodes) < len(circuit.nodes)
    # Exhaust all assignments to the original sources on all cube inputs. The
    # pruning transformation must preserve the DAG's function, not just labels.
    evaluations = 0
    for point in range(1 << circuit.width):
        for ys in product((0, 1), repeat=circuit.oracle_count):
            reduced = tuple(ys[j] for j in result.used_oracle_indices)
            assert circuit.values(point, ys)[circuit.root] == result.pruned_circuit.values(
                point, reduced)[result.pruned_circuit.root]
            evaluations += 1
    return evaluations, pairs


def verify_sources_and_weights() -> tuple[int, int]:
    cases = pairs = 0
    for n, k, guard_size in ((4, 3, 2), (5, 3, 2), (5, 4, 2), (5, 4, 3), (6, 4, 2)):
        circuit, p, q, rectangles = guard_instance(n, k, tuple(combinations(range(n), guard_size)))
        result = normalize_positive_profiles(circuit, p, q, rectangles)
        pairs += check_normalization(circuit, p, q, rectangles, result)
        cases += 1
    for r in (1, 2, 4):
        for epsilon in (Fraction(), Fraction(1, 3), Fraction(1)):
            circuit, p, q, rectangles, _ = sharp_instance(r, epsilon)
            result = normalize_positive_profiles(circuit, p, q, rectangles)
            pairs += check_normalization(circuit, p, q, rectangles, result)
            assert result.profile_count == r + 1  # includes zero-mass inputs
            assert result.locality == result.original_locality == epsilon ** 2 / r
            cases += 1
    # No oracles: the empty profile is retained and has an empty negative side.
    circuit = Circuit(2, 0, (Node("input", (0,)),), 0)
    p, q, rectangles = {1: Fraction(7, 3)}, {2: Fraction(5, 2)}, ()
    result = normalize_positive_profiles(circuit, p, q, rectangles)
    pairs += check_normalization(circuit, p, q, rectangles, result)
    assert result.profile_count == 1 and result.cells[0].profile == frozenset()
    assert result.locality == 0 and len(result.circuit.nodes) == 3
    return cases + 1, pairs


def verify_nonconstant_extension() -> tuple[int, int, int]:
    from verify_guard_clo import build_guard_clo, coloring_counts
    cases = below_checks = pairs = 0
    for n, k, guard_size in ((5, 4, 2), (5, 4, 3), (6, 4, 2)):
        counts = coloring_counts(n, k - 1, "nonconstant")
        source_counts = coloring_counts(n, k - 1, "onto")
        full = build_guard_clo(n, k, tuple(combinations(range(n), guard_size)), counts)
        circuit = Circuit(len(full.edges), len(full.rectangles),
                          tuple(Node(node.kind, node.data) for node in full.circuit.nodes), full.root)
        rectangles = tuple(Rectangle(*full.rectangles[j]) for j in range(len(full.rectangles)))
        p = {u: Fraction(1, len(full.positives)) for u in full.positives}
        q = {v: Fraction(count, sum(counts.values())) for v, count in counts.items()}
        source = frozenset(source_counts)
        retained = {v: q[v] for v in source}
        mass = sum(retained.values())
        conditional = {v: weight / mass for v, weight in retained.items()}
        restricted = tuple(Rectangle(r.positive, r.negative & source) for r in rectangles)
        assert audit(circuit, frozenset(p), frozenset(q), rectangles).robust
        # Check exactly the two order facts used by the extension proof.
        for v in q:
            assert any(below(v, w) for w in source)
            below_checks += 1
            if v not in source:
                assert not any(below(w, v) for w in source)
        result = normalize_positive_profiles(circuit, p, retained, restricted)
        conditional_result = normalize_positive_profiles(circuit, p, conditional, restricted)
        pairs += check_normalization(circuit, p, retained, restricted, result)
        assert result.circuit == conditional_result.circuit
        assert result.rectangles == conditional_result.rectangles
        assert result.locality == mass * conditional_result.locality
        assert result.locality == product_mass(p, q, result.rectangles)
        assert result.locality <= product_mass(p, q, rectangles)
        assert rectangle_pairs(result.rectangles) <= rectangle_pairs(rectangles)
        assert audit(result.circuit, frozenset(p), frozenset(q), result.rectangles).robust
        cases += 1
    return cases, below_checks, pairs


def verify_rejections() -> int:
    cases = 0

    def rejects(circuit, p, q, rectangles):
        nonlocal cases
        try:
            normalize_positive_profiles(circuit, p, q, rectangles)
        except ValueError:
            cases += 1
        else:
            raise AssertionError("Invalid normalization input was accepted")

    identity = Circuit(2, 1, (Node("oracle", (0,)),), 0)
    # A comparable positive point inherits a promise without literal membership.
    positive_rectangle = (Rectangle(frozenset({1}), frozenset({0})),)
    assert audit(identity, frozenset({1, 3}), frozenset({0}), positive_rectangle).robust
    assert fix_oracles(identity, (0,)).values(3, ())[0] == 0
    rejects(identity, {1: 1, 3: 1}, {0: 1}, positive_rectangle)
    # A comparable negative inherits a zero below the literal promise side.
    negative_rectangle = (Rectangle(frozenset({3}), frozenset({1})),)
    assert audit(identity, frozenset({3}), frozenset({0, 1}), negative_rectangle).robust
    assert fix_oracles(identity, (1,)).values(0, ())[0] == 1
    rejects(identity, {3: 1}, {0: 1, 1: 1}, negative_rectangle)
    rejects(identity, {1: 1}, {2: 1}, (Rectangle(frozenset(), frozenset()),))
    ordinary = Circuit(2, 0, (Node("input", (0,)),), 0)
    rejects(ordinary, {}, {2: 1}, ())
    rejects(ordinary, {1: 1}, {}, ())
    rejects(ordinary, {1: -1}, {2: 1}, ())
    rejects(ordinary, {1: 0.5}, {2: 1}, ())
    rejects(ordinary, {1: 1}, {1: 1}, ())
    rejects(ordinary, {4: 1}, {2: 1}, ())
    rejects(identity, {1: 1}, {2: 1}, ())
    return cases


def main() -> None:
    exhaustive = verify_exhaustive_small()
    shared = verify_shared_dag()
    sources = verify_sources_and_weights()
    extension = verify_nonconstant_extension()
    rejected = verify_rejections()
    print("Positive-profile normal form verified")
    print(f"  Exhaustive candidates: {exhaustive[0]}; robust normalizations: {exhaustive[1]}")
    print(f"  Independent admissible oracle-function choices: {exhaustive[2]}")
    print(f"  Shared-DAG pruning evaluations: {shared[0]}")
    print(f"  Source/weight/boundary cases: {sources[0]}")
    print(f"  Nonconstant-domain extensions: {extension[0]}; refinement checks: {extension[1]}")
    print(f"  Pointwise rectangle containment checks: {exhaustive[3] + shared[1] + sources[1] + extension[2]}")
    print(f"  Rejected invalid or unsupported inputs: {rejected}")


if __name__ == "__main__":
    main()
