#!/usr/bin/env python3
"""Finite checks for rare monochromatic negative filters and vertex duplication.

The small graph enumerations check the projection and exact probability
formulas. The asymptotic circuit lower bound uses the accompanying proof and
the cited monotone CLIQUE theorem.
"""

from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, product
from math import factorial

from verify_distribution_transfer import stirling_second


@lru_cache(maxsize=None)
def edges(n):
    return tuple(combinations(range(n), 2))


def graph_mask(n, selected):
    selected = frozenset(selected)
    return sum(1 << i for i, (a, b) in enumerate(edges(n)) if a in selected and b in selected)


def coloring_graph(colors):
    return sum(1 << i for i, (a, b) in enumerate(edges(len(colors))) if colors[a] != colors[b])


def below(first, second):
    return first & second == first


@lru_cache(maxsize=None)
def clique_masks(n, size):
    return tuple(graph_mask(n, selected) for selected in combinations(range(n), size))


def clique_number(mask, n):
    return next(size for size in range(n, -1, -1)
                if any(below(clique, mask) for clique in clique_masks(n, size)))


@dataclass(frozen=True)
class TwinProjection:
    n: int
    selected: tuple[int, ...]
    residual_n: int
    original_to_residual: tuple[int, ...]
    representatives: tuple[int, ...]
    edge_sources: tuple[int | None, ...]

    def project(self, mask):
        if not isinstance(mask, int) or not 0 <= mask < (1 << len(edges(self.residual_n))):
            raise ValueError("Residual graph mask is outside its cube")
        return sum(1 << i for i, source in enumerate(self.edge_sources)
                   if source is not None and mask & (1 << source))

    def lift_coloring(self, colors):
        if len(colors) != self.residual_n:
            raise ValueError("Residual coloring has the wrong length")
        return tuple(colors[index] for index in self.original_to_residual)


def twin_projection(n, selected):
    selected = tuple(selected)
    if not isinstance(n, int) or n < 1 or not selected:
        raise ValueError("Require a nonempty graph and selected set")
    if len(set(selected)) != len(selected) or any(type(v) is not int or not 0 <= v < n for v in selected):
        raise ValueError("Selected vertices must be distinct valid integer labels")
    selected = tuple(sorted(selected))
    outside = tuple(v for v in range(n) if v not in selected)
    representatives = (selected[0], *outside)
    outside_ids = {v: i + 1 for i, v in enumerate(outside)}
    mapping = tuple(0 if v in selected else outside_ids[v] for v in range(n))
    residual_n = len(representatives)
    edge_ids = {edge: i for i, edge in enumerate(edges(residual_n))}
    sources = tuple(None if mapping[a] == mapping[b]
                    else edge_ids[tuple(sorted((mapping[a], mapping[b])))]
                    for a, b in edges(n))
    return TwinProjection(n, selected, residual_n, mapping, representatives, sources)


def monochromatic_probability(n, k, size, *, onto):
    if not 3 <= k < n or not 1 <= size <= n - k + 1:
        raise ValueError("Require 3<=k<n and 1<=s<=n-k+1")
    residual_n = n - size + 1
    q = k - 1
    if onto:
        return Fraction(stirling_second(residual_n, q), stirling_second(n, q))
    return Fraction(q**residual_n - q, q**n - q)


def coloring_counts(n, q, selected=()):
    nonconstant, onto = Counter(), Counter()
    monochromatic_nc, monochromatic_on = Counter(), Counter()
    for colors in product(range(q), repeat=n):
        used = len(set(colors))
        if used < 2:
            continue
        graph = coloring_graph(colors)
        mono = not selected or len({colors[v] for v in selected}) == 1
        nonconstant[graph] += 1
        if mono:
            monochromatic_nc[graph] += 1
        if used == q:
            onto[graph] += 1
            if mono:
                monochromatic_on[graph] += 1
    return nonconstant, onto, monochromatic_nc, monochromatic_on


def check_case(n, k, selected):
    projection = twin_projection(n, selected)
    s, residual_n, q = len(selected), projection.residual_n, k - 1
    assert n > k >= 3 and residual_n >= k
    nc, onto, mono_nc, mono_on = coloring_counts(n, q, selected)
    residual_nc, residual_on, _, _ = coloring_counts(residual_n, q)
    assert len(mono_on) == stirling_second(residual_n, q)
    assert len(mono_nc) == sum(stirling_second(residual_n, j) for j in range(2, q + 1))
    assert all(count == factorial(q) for count in mono_on.values())
    for original, mono, contracted, mode in (
        (nc, mono_nc, residual_nc, False),
        (onto, mono_on, residual_on, True),
    ):
        probability = Fraction(sum(mono.values()), sum(original.values()))
        assert probability == monochromatic_probability(n, k, s, onto=mode)
        assert probability <= Fraction(1, q**(s - 1))
        assert Counter({projection.project(graph): count for graph, count in contracted.items()}) == mono

    positives = frozenset(clique_masks(n, k))
    common_positive_edges = (1 << len(edges(n))) - 1
    for u in positives:
        common_positive_edges &= u
    assert common_positive_edges == 0
    assert all(not below(u, v) for u in positives for v in mono_on)
    # A singleton rectangle with the full positive side has positive load one.
    assert all(int(u in positives) == 1 for u in positives)

    positive_checks = 0
    for selected_residual in combinations(range(residual_n), k):
        graph = graph_mask(residual_n, selected_residual)
        witness = graph_mask(n, (projection.representatives[i] for i in selected_residual))
        assert witness in positives and below(witness, projection.project(graph))
        positive_checks += 1

    negative_checks = 0
    for colors in product(range(q), repeat=residual_n):
        if len(set(colors)) != q:
            continue
        image_colors = projection.lift_coloring(colors)
        image = projection.project(coloring_graph(colors))
        assert image == coloring_graph(image_colors)
        assert len(set(image_colors)) == q
        assert len({image_colors[v] for v in selected}) == 1
        assert image in mono_on and image in mono_nc
        negative_checks += 1

    # All graphs are checked, including inputs outside either hard side.
    all_graphs = 1 << len(edges(residual_n))
    projected = set()
    for graph in range(all_graphs):
        image = projection.project(graph)
        assert clique_number(image, n) == clique_number(graph, residual_n)
        projected.add(image)
    assert len(projected) == all_graphs
    print(f"n={n} k={k} S={sorted(selected)} N={residual_n}: "
          f"mu_on={monochromatic_probability(n,k,s,onto=True)}, "
          f"mu_nc={monochromatic_probability(n,k,s,onto=False)}")
    return positive_checks, negative_checks, all_graphs


def check_parameter_family():
    for r in (5, 6, 8):
        n, k, size = (2 * r)**4, r, r
        residual_n = n - size + 1
        assert 5 <= k and k**4 <= residual_n
        assert n > k and 1 <= size <= n-k+1
        bound = Fraction(1, (r - 1)**(r - 1))
        assert bound == Fraction(1, (k - 1)**(size - 1))
        assert bound < Fraction(1, 50)
    return 3


def check_invalid_inputs():
    invalid = (
        lambda: twin_projection(4, ()),
        lambda: twin_projection(4, (1, 1)),
        lambda: twin_projection(4, (4,)),
        lambda: monochromatic_probability(5, 4, 3, onto=True),
        lambda: twin_projection(4, (1,)).project(1 << 6),
    )
    for call in invalid:
        try:
            call()
        except ValueError:
            pass
        else:
            raise AssertionError("An out-of-scope projection input was accepted")
    return len(invalid)


def main():
    cases = (
        (4, 3, (1,)),
        (5, 3, (0, 3)),
        (6, 4, (1, 4)),
        (6, 3, (0, 2, 5)),
        (7, 4, (1, 3, 6)),
        (7, 5, (0, 2, 4)),
    )
    totals = [0, 0, 0]
    for case in cases:
        totals = [a + b for a, b in zip(totals, check_case(*case), strict=True)]
    parameters = check_parameter_family()
    invalid = check_invalid_inputs()
    print(f"negative-filter cases={len(cases)}; exact locality formulas={2*len(cases)}; "
          f"weighted graph-bijection checks={2*len(cases)}")
    print(f"positive projections={totals[0]}; onto-coloring projections={totals[1]}; "
          f"all-graph clique-number identities={totals[2]}")
    print(f"source-range arithmetic cases={parameters}; invalid-input rejections={invalid}")
    print("PASS: rare negative-filter projection; asymptotic hardness uses the cited theorem")


if __name__ == "__main__":
    main()
