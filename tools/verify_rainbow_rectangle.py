#!/usr/bin/env python3
"""Exact finite checks for RAINBOW_RECTANGLE_HARDNESS.md.

The enumerations check projections and counting identities. The asymptotic
oracle-implementation lower bound comes from the stated mathematical proof.
"""

from collections import Counter
from fractions import Fraction
from itertools import combinations, product
from math import comb, factorial


def falling(a, length):
    if not 0 <= length <= a:
        return 0
    return factorial(a) // factorial(a - length)


def onto_count(n, q):
    return sum((-1) ** j * comb(q, j) * (q - j) ** n for j in range(q + 1))


def rainbow_probability(n, k, s, *, onto):
    q = k - 1
    if onto:
        outside = sum(
            (-1) ** j * comb(q - s, j) * (q - j) ** (n - s)
            for j in range(q - s + 1)
        )
        return Fraction(falling(q, s) * outside, onto_count(n, q))
    numerator = falling(q, s) * q ** (n - s) - (q if s <= 1 else 0)
    return Fraction(numerator, q**n - q)


def graph_mask(vertices, edges):
    vertices = frozenset(vertices)
    return sum(1 << i for i, (a, b) in enumerate(edges) if a in vertices and b in vertices)


def color_mask(coloring, edges):
    return sum(1 << i for i, (a, b) in enumerate(edges) if coloring[a] != coloring[b])


def below(first, second):
    return first & second == first


def clique_exists(mask, vertices, size, edges):
    return any(below(graph_mask(choice, edges), mask) for choice in combinations(vertices, size))


def check_case(n, k, selected):
    selected = frozenset(selected)
    s = len(selected)
    assert n > k >= 3 and 0 <= s <= k - 2
    vertices = tuple(range(n))
    remaining = tuple(v for v in vertices if v not in selected)
    edges = tuple(combinations(vertices, 2))
    edge_ids = {edge: i for i, edge in enumerate(edges)}
    residual_edges = tuple(combinations(remaining, 2))
    residual_ids = tuple(edge_ids[edge] for edge in residual_edges)
    forced = sum(1 << i for i, edge in enumerate(edges) if any(v in selected for v in edge))

    def project(mask):
        return forced | sum(1 << edge_id for bit, edge_id in enumerate(residual_ids)
                            if mask & (1 << bit))

    all_positives = tuple(graph_mask(b, edges) for b in combinations(vertices, k))
    positives = tuple(graph_mask(b, edges) for b in combinations(vertices, k)
                      if selected <= set(b))
    assert len(positives) == comb(n - s, k - s)
    positive_probability = Fraction(len(positives), len(all_positives))
    assert positive_probability == Fraction(falling(k, s), falling(n, s))
    assert positive_probability <= Fraction(k, n) ** s

    q = k - 1
    negatives_nc, negatives_on = Counter(), Counter()
    rainbow_nc, rainbow_on = Counter(), Counter()
    for coloring in product(range(q), repeat=n):
        colors_used = len(set(coloring))
        if colors_used < 2:
            continue
        graph = color_mask(coloring, edges)
        rainbow = len({coloring[v] for v in selected}) == s
        negatives_nc[graph] += 1
        if rainbow:
            rainbow_nc[graph] += 1
        if colors_used == q:
            negatives_on[graph] += 1
            if rainbow:
                rainbow_on[graph] += 1

    for negatives, rainbow, onto in (
        (negatives_nc, rainbow_nc, False),
        (negatives_on, rainbow_on, True),
    ):
        actual = Fraction(sum(rainbow.values()), sum(negatives.values()))
        expected = rainbow_probability(n, k, s, onto=onto)
        assert actual == expected
        assert positive_probability * actual <= Fraction(k, n) ** s
        assert all(not below(u, v) for u in positives for v in rainbow)

    # A rectangle of this kind has no ordinary input literal separating it.
    common_positive_edges = (1 << len(edges)) - 1
    for u in positives:
        common_positive_edges &= u
    assert common_positive_edges == graph_mask(selected, edges)
    negative_edge_union = 0
    for v in rainbow_on:
        negative_edge_union |= v
    assert common_positive_edges & ~negative_edge_union == 0

    residual_k = k - s
    positive_checks = 0
    for subset in combinations(remaining, residual_k):
        residual = graph_mask(subset, residual_edges)
        witness = graph_mask(selected | set(subset), edges)
        assert witness in positives
        assert below(witness, project(residual))
        positive_checks += 1

    # Every residual exactly-(K-1)-partite negative maps into the rainbow side.
    negative_checks = 0
    residual_q = residual_k - 1
    for coloring in product(range(residual_q), repeat=len(remaining)):
        if len(set(coloring)) != residual_q:
            continue
        lookup = dict(zip(remaining, coloring))
        residual = sum(1 << i for i, (a, b) in enumerate(residual_edges)
                       if lookup[a] != lookup[b])
        projected = project(residual)
        assert projected in rainbow_on and projected in rainbow_nc
        negative_checks += 1

    # The canonical monotone oracle itself restricts exactly to residual CLIQUE.
    # All residual graph inputs are covered, not just the minimal hard inputs.
    all_graph_checks = 0
    for residual in range(1 << len(residual_edges)):
        original = project(residual)
        oracle_value = any(below(u, original) for u in positives)
        expected = clique_exists(residual, remaining, residual_k, residual_edges)
        assert oracle_value == expected
        all_graph_checks += 1

    # Singleton rectangle family: every positive-side load is either zero or one.
    assert max(int(u in positives) for u in all_positives) == 1
    locality_on = positive_probability * rainbow_probability(n, k, s, onto=True)
    locality_nc = positive_probability * rainbow_probability(n, k, s, onto=False)
    print(f"n={n} k={k} S={sorted(selected)}: mu_on={locality_on}, mu_nc={locality_nc}")
    return positive_checks, negative_checks, all_graph_checks


def check_asymptotic_parameters():
    for r in (5, 6, 8):
        n, k, s = (2 * r) ** 4, 2 * r, r
        residual_n, residual_k = n - s, k - s
        assert 5 <= residual_k and residual_k**4 <= residual_n
        assert k**4 <= n
        probability = Fraction(comb(n - s, k - s), comb(n, k))
        bound = Fraction(1, (8 * r**3) ** r)
        assert Fraction(k, n) ** s == bound
        assert probability <= bound < Fraction(1, 50)
    return 3


def main():
    cases = (
        (5, 3, ()),
        (5, 3, (2,)),
        (6, 4, (1,)),
        (6, 4, (1, 4)),
        (7, 5, (0, 3)),
        (7, 5, (0, 3, 6)),
    )
    totals = [0, 0, 0]
    for case in cases:
        totals = [a + b for a, b in zip(totals, check_case(*case))]
    parameter_cases = check_asymptotic_parameters()
    print(f"rainbow rectangle cases: {len(cases)}; exact locality formulas: {2*len(cases)}")
    print(f"positive projections: {totals[0]}; surjective negative coloring projections: {totals[1]}")
    print(f"all-residual-graph oracle restriction identities: {totals[2]}")
    print(f"parameter choices in the published residual lower-bound range: {parameter_cases}")
    print("PASS: finite rainbow-rectangle checks; asymptotic hardness uses the cited theorem.")


if __name__ == "__main__":
    main()
