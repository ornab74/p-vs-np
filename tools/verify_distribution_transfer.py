#!/usr/bin/env python3
"""Finite exact checks for nonconstant-to-surjective CLO distribution transfer.

The small coloring and oracle-valuation cases test identities and extension
geometry. They are not experiments establishing an asymptotic circuit bound.
"""

from __future__ import annotations

from collections import Counter
from fractions import Fraction
from itertools import combinations, product
from math import comb, factorial
from typing import Callable


def stirling_second(n: int, parts: int) -> int:
    if n < 0 or parts < 0:
        raise ValueError("n and parts must be nonnegative")
    values = [0] * (parts + 1)
    values[0] = 1
    for _ in range(n):
        previous = values
        values = [0] * (parts + 1)
        for j in range(1, parts + 1):
            values[j] = previous[j - 1] + j * previous[j]
    return values[parts]


def edge_order(n: int) -> tuple[tuple[int, int], ...]:
    return tuple(combinations(range(n), 2))


def clique_graph(vertices: frozenset[int], edges: tuple[tuple[int, int], ...]) -> int:
    return sum(1 << i for i, (u, v) in enumerate(edges) if u in vertices and v in vertices)


def coloring_graph(colors: tuple[int, ...], edges: tuple[tuple[int, int], ...]) -> int:
    return sum(1 << i for i, (u, v) in enumerate(edges) if colors[u] != colors[v])


def below(a: int, b: int) -> bool:
    return a & b == a


def coloring_counts(n: int, k: int) -> tuple[Counter[int], Counter[int], dict[int, int]]:
    if not 3 <= k <= n:
        raise ValueError("finite checks require 3 <= k <= n")
    q = k - 1
    edges = edge_order(n)
    nonconstant: Counter[int] = Counter()
    onto: Counter[int] = Counter()
    graph_parts: dict[int, int] = {}
    for colors in product(range(q), repeat=n):
        used = len(set(colors))
        if used < 2:
            continue
        graph = coloring_graph(colors, edges)
        nonconstant[graph] += 1
        if used == q:
            onto[graph] += 1
        assert graph_parts.get(graph, used) == used
        graph_parts[graph] = used
    return nonconstant, onto, graph_parts


def event_mass(
    positives: list[int], negatives: Counter[int], event: Callable[[int, int], bool]
) -> Fraction:
    numerator = sum(
        multiplicity
        for u in positives
        for v, multiplicity in negatives.items()
        if event(u, v)
    )
    return Fraction(numerator, len(positives) * sum(negatives.values()))


def check_counting_and_conditioning(n: int, k: int) -> int:
    q = k - 1
    nc, onto, parts = coloring_counts(n, k)
    assert sum(nc.values()) == q**n - q
    assert sum(onto.values()) == factorial(q) * stirling_second(n, q)
    assert len(onto) == stirling_second(n, q)
    assert len(nc) == sum(stirling_second(n, j) for j in range(2, q + 1))
    assert all(count == factorial(q) for count in onto.values())
    assert all(count == factorial(q) // factorial(q - parts[g]) for g, count in nc.items())

    ratio = Fraction(sum(onto.values()), sum(nc.values()))
    expected_ratio = Fraction(factorial(q) * stirling_second(n, q), q**n - q)
    assert ratio == expected_ratio

    edges = edge_order(n)
    positives = [clique_graph(frozenset(b), edges) for b in combinations(range(n), k)]
    assert len(positives) == comb(n, k)
    anchor_edges = [clique_graph(frozenset(a), edges) for a in [(0, 1), (1, 2)]]
    events: list[Callable[[int, int], bool]] = [
        lambda u, v: v in onto,
        lambda u, v: v not in onto,
        lambda u, v: u == positives[0],
        lambda u, v: any(below(a, u) and v & a == 0 for a in anchor_edges),
    ]
    for event in events:
        mu_nc = event_mass(positives, nc, event)
        mu_on = event_mass(positives, onto, event)
        restricted_nc = event_mass(positives, nc, lambda u, v: v in onto and event(u, v))
        assert mu_on == restricted_nc / ratio
        assert mu_on <= mu_nc / ratio
    return len(events)


def monotone_on(values: dict[int, int]) -> bool:
    return all(not below(a, b) or fa <= fb for a, fa in values.items() for b, fb in values.items())


def check_all_oracle_extensions() -> tuple[int, int]:
    # This deliberately small case is outside the source theorem's regime.
    # Since k=n, the old domain need not be an antichain: enumerate all
    # valuations and filter for actual monotonicity instead of assuming it.
    n, k = 4, 4
    edges = edge_order(n)
    positives = {clique_graph(frozenset(b), edges) for b in combinations(range(n), k)}
    nc, onto, _ = coloring_counts(n, k)
    old_domain = sorted(positives | set(onto))
    omitted = set(nc) - set(onto)
    assert omitted
    assert not any(below(a, b) for a in old_domain for b in omitted)

    candidates = 0
    admissible = 0
    for bits in product((0, 1), repeat=len(old_domain)):
        candidates += 1
        original = dict(zip(old_domain, bits, strict=True))
        if not monotone_on(original):
            continue
        admissible += 1
        extended = original | {v: 0 for v in omitted}
        assert monotone_on(extended)

        # These are the largest possible promised sides for this valuation.
        # Any Ui and Vi allowed by the restricted promises are subsets of them.
        positive_promises = {u for u in positives if original[u] == 1}
        negative_promises = omitted | {v for v in onto if original[v] == 0}
        assert all(extended[u] == 1 for u in positive_promises)
        assert all(extended[v] == 0 for v in negative_promises)

        total = {
            x: int(any(value == 1 and below(a, x) for a, value in extended.items()))
            for x in range(1 << len(edges))
        }
        assert all(total[a] == value for a, value in extended.items())
        assert all(
            total[x] <= total[x | (1 << i)]
            for x in total
            for i in range(len(edges))
            if not x & (1 << i)
        )
    assert candidates == 128
    assert admissible == 65
    return candidates, admissible


def check_target_range_probabilities() -> int:
    cases = [(625, 5), (1296, 6), (4096, 8)]
    for n, k in cases:
        assert 5 <= k and k**4 <= n
        q = k - 1
        ratio = Fraction(factorial(q) * stirling_second(n, q), q**n - q)
        missing_color_bound = Fraction(q * (q - 1) ** n, q**n)
        assert ratio >= 1 - missing_color_bound
        assert missing_color_bound < Fraction(1, 2)
        assert ratio > Fraction(1, 2)
        assert Fraction(1, 50) / ratio < Fraction(1, 25) < Fraction(1, 16)
    return len(cases)


def main() -> None:
    small_cases = [(4, 3), (4, 4), (5, 3), (5, 4), (6, 4), (6, 5)]
    event_checks = sum(check_counting_and_conditioning(n, k) for n, k in small_cases)
    candidates, admissible = check_all_oracle_extensions()
    target_cases = check_target_range_probabilities()
    print(f"exact coloring cases={len(small_cases)}; event-conditioning checks={event_checks}")
    print(
        f"oracle-extension valuations: candidates={candidates}, monotone={admissible}; "
        f"full-cube extensions checked={admissible} (auxiliary n=4,k=4 case)"
    )
    print(f"exact probability checks inside the lower-bound parameter range={target_cases}")
    print("nonconstant-to-surjective distribution transfer: PASS")


if __name__ == "__main__":
    main()
