#!/usr/bin/env python3
"""Reference guard CLOs and exact finite locality/robustness checks.

The CLIQUE construction reproduces Krajicek--Oliveira, Lemma 2.
These finite checks do not construct a polynomial-size unrestricted separator.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations, product
from math import comb, prod

from verify_hybrid_clo_protocol import Circuit, below, oracle_bounds
from verify_robust_clo import (
    Circuit as CertifiedCircuit,
    Node as CertifiedNode,
    Rectangle,
    audit,
    check_certificate,
)


def falling(q: int, s: int) -> int:
    return prod(range(q - s + 1, q + 1)) if 0 <= s <= q else 0


def onto_count(n: int, q: int) -> int:
    return sum((-1) ** j * comb(q, j) * (q - j) ** n for j in range(q + 1))


def exact_rainbow_probability(n: int, q: int, s: int, mode: str) -> Fraction:
    if not (2 <= s <= n and 2 <= q <= n and mode in {"onto", "nonconstant"}):
        raise ValueError("Require 2<=s<=n, 2<=q<=n and a named coloring measure")
    if s > q:
        return Fraction(0)
    if mode == "nonconstant":
        return Fraction(falling(q, s) * q ** (n - s), q**n - q)
    extensions = sum(
        (-1) ** j * comb(q - s, j) * (q - j) ** (n - s)
        for j in range(q - s + 1)
    )
    return Fraction(falling(q, s) * extensions, onto_count(n, q))


def coloring_counts(n: int, q: int, mode: str) -> Counter[int]:
    if not (2 <= q <= n and mode in {"onto", "nonconstant"}):
        raise ValueError("Require 2<=q<=n and a named coloring measure")
    edges = tuple(combinations(range(n), 2))
    counts: Counter[int] = Counter()
    for coloring in product(range(q), repeat=n):
        used = len(set(coloring))
        if (mode == "onto" and used != q) or (mode == "nonconstant" and used < 2):
            continue
        mask = sum(1 << i for i, (a, b) in enumerate(edges) if coloring[a] != coloring[b])
        counts[mask] += 1
    return counts


@dataclass
class GuardCLO:
    circuit: Circuit
    root: int
    n: int
    k: int
    edges: tuple[tuple[int, int], ...]
    guards: tuple[tuple[int, ...], ...]
    rectangles: dict[int, tuple[frozenset[int], frozenset[int]]]
    positives: frozenset[int]
    negative_counts: Counter[int]


def build_guard_clo(n: int, k: int, guard_family, negative_counts: Counter[int]) -> GuardCLO:
    """Assign each positive to its first contained guard; discard empty parts.

    Caller order is preserved, with repeated vertex sets deduplicated on their
    first occurrence. Mixed guard sizes are allowed. The negative distribution
    must be supplied explicitly, including graph multiplicities.
    """
    if not 3 <= k < n:
        raise ValueError("Require 3<=k<n")
    edges = tuple(combinations(range(n), 2))
    edge_id = {edge: i for i, edge in enumerate(edges)}
    family = tuple(dict.fromkeys(tuple(sorted(s)) for s in guard_family))
    if any(len(set(s)) != len(s) or not 2 <= len(s) <= k
           or any(v < 0 or v >= n for v in s) for s in family):
        raise ValueError("Guards must contain 2..k distinct graph vertices")
    if not negative_counts or any(
        not isinstance(count, int) or count <= 0 for count in negative_counts.values()
    ):
        raise ValueError("Negative distribution must have positive integer weights")
    if any(type(mask) is not int or not 0 <= mask < 1 << len(edges) for mask in negative_counts):
        raise ValueError("Negative masks must be integers in the graph encoding range")

    def clique_mask(vertices):
        return sum(1 << edge_id[e] for e in combinations(vertices, 2))

    positives = frozenset(clique_mask(b) for b in combinations(range(n), k))
    if any(below(u, v) for u in positives for v in negative_counts):
        raise ValueError("A supplied negative contains a positive clique")
    groups = {s: set() for s in family}
    for b in combinations(range(n), k):
        contained = next((s for s in family if set(s) <= set(b)), None)
        if contained is None:
            raise ValueError(f"Uncovered positive clique: {b}")
        groups[contained].add(clique_mask(b))
    guards = tuple(s for s in family if groups[s])

    circuit = Circuit(0)
    inputs = {}
    terms = []
    rectangles = {}
    for j, s in enumerate(guards):
        children = []
        for edge in combinations(s, 2):
            i = edge_id[edge]
            if i not in inputs:
                inputs[i] = circuit.add("input", i)
            children.append(inputs[i])
        guard_node = circuit.combine("and", children)
        guard_mask = clique_mask(s)
        rectangles[j] = (
            frozenset(groups[s]),
            frozenset(v for v in negative_counts if below(guard_mask, v)),
        )
        oracle_node = circuit.add("oracle", j)
        terms.append(circuit.add("and", guard_node, oracle_node))
    root = circuit.combine("or", terms)
    return GuardCLO(circuit, root, n, k, edges, guards, rectangles, positives, negative_counts.copy())


def check_robustness(clo: GuardCLO, enumerate_choices: bool = False) -> tuple[int, int]:
    extreme_checks = 0
    assignments_checked = 0
    for mask, wanted in [(u, 1) for u in clo.positives] + [(v, 0) for v in clo.negative_counts]:
        bounds = [oracle_bounds(mask, rectangle) for rectangle in clo.rectangles.values()]
        worst_values = {j: bound[0 if wanted else 1] for j, bound in enumerate(bounds)}
        assert clo.circuit.values(mask, worst_values)[clo.root] == wanted
        extreme_checks += 1
        if enumerate_choices:
            for values in product(*(range(lo, hi + 1) for lo, hi in bounds)):
                assert clo.circuit.values(mask, dict(enumerate(values)))[clo.root] == wanted
                assignments_checked += 1
    return extreme_checks, assignments_checked


def check_complete_certificate(clo: GuardCLO, *, literal_promises: bool = False) -> None:
    """Check each actual guard DAG using the separate complete certificate API."""
    circuit = CertifiedCircuit(
        width=len(clo.edges),
        oracle_count=len(clo.rectangles),
        nodes=tuple(CertifiedNode(node.kind, node.data) for node in clo.circuit.nodes),
        root=clo.root,
    )
    rectangles = tuple(Rectangle(*clo.rectangles[j]) for j in range(len(clo.rectangles)))
    negatives = frozenset(clo.negative_counts)
    result = audit(circuit, clo.positives, negatives, rectangles)
    assert result.robust and result.failure is None
    check_certificate(circuit, clo.positives, negatives, rectangles, result.labels)
    if literal_promises:
        check_certificate(
            circuit, clo.positives, negatives, rectangles, result.labels,
            literal_promises=True,
        )


def union_locality(clo: GuardCLO) -> Fraction:
    hits = sum(
        count for u in clo.positives for v, count in clo.negative_counts.items()
        if any(u in pos and v in neg for pos, neg in clo.rectangles.values())
    )
    return Fraction(hits, len(clo.positives) * sum(clo.negative_counts.values()))


def verify_case(n: int, k: int, s: int, mode: str) -> tuple[int, int]:
    q = k - 1
    negatives = coloring_counts(n, q, mode)
    clo = build_guard_clo(n, k, combinations(range(n), s), negatives)
    assert len(clo.guards) == comb(n - k + s, s)
    assert sum(len(pos) for pos, _ in clo.rectangles.values()) == comb(n, k)
    assert all(sum(u in pos for pos, _ in clo.rectangles.values()) == 1 for u in clo.positives)
    for s_vertices, (positive_side, _) in zip(clo.guards, clo.rectangles.values(), strict=True):
        assert len(positive_side) == comb(n - max(s_vertices) - 1, k - s)

    actual = union_locality(clo)
    expected = exact_rainbow_probability(n, q, s, mode)
    assert actual == expected, (n, k, s, mode, actual, expected)
    r = len(clo.guards)
    used_inputs = sum(node.kind == "input" for node in clo.circuit.nodes)
    exact_nodes = used_inputs + r * (comb(s, 2) + 2) - 1
    assert len(clo.circuit.nodes) == exact_nodes
    check_complete_certificate(clo, literal_promises=mode == "onto")
    checks = check_robustness(clo, enumerate_choices=r <= 6)
    print(f"n={n} k={k} s={s} {mode}: guards={r}, nodes={exact_nodes}, locality={actual}, robust=PASS")
    return checks


def verify_mutations() -> int:
    n, k, s = 5, 4, 2
    negatives = coloring_counts(n, k - 1, "onto")
    clo = build_guard_clo(n, k, combinations(range(n), s), negatives)
    # Dropping guards lets unconstrained oracle values accept a negative.
    assert any(any(oracle_bounds(v, rect)[1] for rect in clo.rectangles.values()) for v in negatives)

    # Monochromatic negative promises belong to a different construction.
    # On a guard-passing negative they may leave the oracle free to be one.
    wrong_rectangles = {}
    edge_id = {e: i for i, e in enumerate(clo.edges)}
    for j, vertices in enumerate(clo.guards):
        guard_mask = sum(1 << edge_id[e] for e in combinations(vertices, 2))
        wrong_rectangles[j] = (clo.rectangles[j][0], frozenset(v for v in negatives if not v & guard_mask))
    assert any(
        clo.circuit.values(v, {j: oracle_bounds(v, rect)[1] for j, rect in wrong_rectangles.items()})[clo.root]
        for v in negatives
    )
    try:
        build_guard_clo(n, k, [(0, 1)], negatives)
    except ValueError as error:
        assert "Uncovered" in str(error)
    else:
        raise AssertionError("An uncovered positive family was accepted")
    invalid_masks = (-1, 1 << comb(n, 2), "0", 1.5)
    for invalid in invalid_masks:
        try:
            build_guard_clo(n, k, combinations(range(n), s), Counter({invalid: 1}))
        except ValueError as error:
            assert "Negative masks" in str(error)
        else:
            raise AssertionError(f"An invalid graph mask was accepted: {invalid!r}")
    return 3 + len(invalid_masks)


def verify_ordered_families() -> tuple[int, int]:
    """Reversing a mixed family changes its partition and its exact locality."""
    n, k = 5, 4
    negatives = coloring_counts(n, k - 1, "onto")
    # The repeated pair also checks normalized deduplication. Putting the
    # triple last leaves it unused; putting it first gives it two positives.
    family = ((1, 0), (0, 1), (0, 2), (1, 2), (2, 1, 0))
    forward = build_guard_clo(n, k, family, negatives)
    backward = build_guard_clo(n, k, reversed(family), negatives)
    assert forward.guards == ((0, 1), (0, 2), (1, 2))
    assert backward.guards == ((0, 1, 2), (1, 2), (0, 2), (0, 1))
    assert [len(pos) for pos, _ in forward.rectangles.values()] == [3, 1, 1]
    assert [len(pos) for pos, _ in backward.rectangles.values()] == [2, 1, 1, 1]
    witness = sum(1 << i for i, edge in enumerate(forward.edges) if set(edge) <= {0, 1, 2, 3})
    assert witness in forward.rectangles[0][0] and witness in backward.rectangles[0][0]
    assert forward.guards[0] != backward.guards[0]
    assert union_locality(forward) == Fraction(19, 25)
    assert union_locality(backward) == Fraction(3, 5)
    for clo in (forward, backward):
        check_complete_certificate(clo, literal_promises=True)
    checks = [check_robustness(clo, enumerate_choices=True) for clo in (forward, backward)]
    print("ordered mixed guards: active terms 3 -> 4; locality 19/25 -> 3/5; robust=PASS")
    return tuple(sum(check[i] for check in checks) for i in range(2))


def choose_guard_size(k: int, epsilon: Fraction) -> int:
    """Choose s using the proved factor-two conditioning upper bound."""
    if not (k >= 3 and 0 < epsilon < 1):
        raise ValueError("Require k>=3 and 0<epsilon<1")
    q = k - 1
    return next(s for s in range(2, k + 1) if Fraction(2 * falling(q, s), q**s) <= epsilon)


def verify_parameter_bounds() -> int:
    epsilon = Fraction(1, 50)
    for k in (5, 16, 100):
        # n=k^4 is inside the source range; only the arithmetic bound is
        # checked here. No enormous circuit or coloring domain is enumerated.
        n = k**4
        q = k - 1
        s = choose_guard_size(k, epsilon)
        bound = Fraction(2 * falling(q, s), q**s)
        assert 5 <= k and k**4 <= n and bound <= epsilon
        print(f"analytic parameter check n={n} k={k} s={s}: factor-two bound={float(bound):.8g}")
    return 3


def main() -> None:
    parameters = [(4, 3, 2), (5, 4, 2), (6, 4, 3), (6, 5, 3), (6, 5, 4), (5, 4, 4)]
    total_extremes = 0
    total_assignments = 0
    for n, k, s in parameters:
        for mode in ("onto", "nonconstant"):
            extremes, assignments = verify_case(n, k, s, mode)
            total_extremes += extremes
            total_assignments += assignments
    extremes, assignments = verify_ordered_families()
    total_extremes += extremes
    total_assignments += assignments
    mutations = verify_mutations()
    parameter_checks = verify_parameter_bounds()
    print(f"constructed guard CLOs={2*len(parameters)+2}; worst-oracle input checks={total_extremes}")
    print(f"additional pointwise oracle assignments={total_assignments}; invalid-construction regressions={mutations}")
    print(f"complete-checker audits={2*len(parameters)+2}; closure certificates={2*len(parameters)+2}; "
          f"surjective literal-promise certificates={len(parameters)+2}")
    print(f"large-regime arithmetic checks={parameter_checks}")
    print("PASS: published guard construction reproduced; unrestricted compression remains open.")


if __name__ == "__main__":
    main()
