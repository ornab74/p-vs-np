#!/usr/bin/env python3
"""Exact weighted covers of a finite union of product rectangles.

The minimum cover is computed by a rational-capacity maximum flow. The bound
cost**2 <= rectangle_count * locality uses the union's product mass and needs
no overlap hypothesis. Explicit-domain complexity is not succinct complexity.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations_with_replacement, product
from typing import Iterable, Mapping


@dataclass(frozen=True)
class CoverResult:
    positive_cover: frozenset[int]
    negative_cover: frozenset[int]
    orientations: tuple[int, ...]
    cost: Fraction
    locality: Fraction
    rectangle_count: int
    positive_mass: Fraction
    negative_mass: Fraction
    flow: tuple[tuple[int, int, Fraction], ...]


def _measure(weights: Mapping[int, int | Fraction]) -> dict[int, Fraction]:
    result = {}
    for point, weight in weights.items():
        if not isinstance(point, int):
            raise ValueError("Point identifiers must be integers")
        if not isinstance(weight, (int, Fraction)) or weight < 0:
            raise ValueError("Weights must be nonnegative integers or Fractions")
        result[point] = Fraction(weight)
    return result


def minimum_rectangle_cover(
    positive_weights: Mapping[int, int | Fraction],
    negative_weights: Mapping[int, int | Fraction],
    rectangles: Iterable[tuple[Iterable[int], Iterable[int]]],
) -> CoverResult:
    """Return an exact minimum weighted vertex cover and whole-side choices.

    Weights are arbitrary finite nonnegative rational measures; they are never
    normalized. With totals P,Q and union product mass mu, the result has
    cost <= min(P,Q) and cost**2 <= R*mu. Empty spaces, empty sides, duplicate
    rectangles and zero weights are allowed. Floats are rejected.

    An orientation is 0 when the rectangle's positive side is selected and 1
    when its negative side is selected. The selected-side unions have the same
    optimal cost as the returned cover, though zero-weight vertices may differ.
    """
    p, q = _measure(positive_weights), _measure(negative_weights)
    normalized = []
    for sides in rectangles:
        try:
            left, right = sides
            left, right = frozenset(left), frozenset(right)
        except (TypeError, ValueError) as error:
            raise ValueError("Each rectangle needs two iterable sides") from error
        if not left <= p.keys() or not right <= q.keys():
            raise ValueError("Rectangle sides must lie in the supplied domains")
        normalized.append((left, right))
    rectangles = tuple(normalized)
    edges = frozenset((u, v) for left, right in rectangles for u in left for v in right)
    p_total, q_total = sum(p.values(), Fraction()), sum(q.values(), Fraction())
    locality = sum((p[u] * q[v] for u, v in edges), Fraction())

    positive = tuple(sorted(p))
    negative = tuple(sorted(q))
    source = 0
    positive_id = {u: i + 1 for i, u in enumerate(positive)}
    negative_id = {v: len(positive) + i + 1 for i, v in enumerate(negative)}
    sink = len(positive) + len(negative) + 1
    residual: list[dict[int, Fraction]] = [{} for _ in range(sink + 1)]

    def add_arc(start: int, end: int, capacity: Fraction) -> None:
        residual[start][end] = capacity
        residual[end][start] = Fraction()

    for u in positive:
        add_arc(source, positive_id[u], p[u])
    # This strictly exceeds every possible flow value, so a minimum cut never
    # needs to sever a positive-to-negative graph edge.
    middle_capacity = min(p_total, q_total) + 1
    for u, v in sorted(edges):
        add_arc(positive_id[u], negative_id[v], middle_capacity)
    for v in negative:
        add_arc(negative_id[v], sink, q[v])

    flow_value = Fraction()
    while True:
        parent = {source: source}
        queue = deque([source])
        while queue and sink not in parent:
            current = queue.popleft()
            for target, capacity in residual[current].items():
                if capacity > 0 and target not in parent:
                    parent[target] = current
                    queue.append(target)
                    if target == sink:
                        break
        if sink not in parent:
            reachable = frozenset(parent)
            break
        bottleneck = None
        current = sink
        while current != source:
            previous = parent[current]
            capacity = residual[previous][current]
            bottleneck = capacity if bottleneck is None else min(bottleneck, capacity)
            current = previous
        if bottleneck is None or bottleneck <= 0:
            raise AssertionError("Invalid augmenting path")
        current = sink
        while current != source:
            previous = parent[current]
            residual[previous][current] -= bottleneck
            residual[current][previous] += bottleneck
            current = previous
        flow_value += bottleneck

    left_cover = frozenset(u for u in positive if positive_id[u] not in reachable)
    right_cover = frozenset(v for v in negative if negative_id[v] in reachable)
    cost = sum((p[u] for u in left_cover), Fraction())
    cost += sum((q[v] for v in right_cover), Fraction())
    if cost != flow_value or not all(u in left_cover or v in right_cover for u, v in edges):
        raise AssertionError("Flow and cut certificates disagree")
    orientations = []
    for left, right in rectangles:
        if left <= left_cover:
            orientations.append(0)
        elif right <= right_cover:
            orientations.append(1)
        else:
            raise AssertionError("A rectangle has neither side in the cover")
    flow = tuple(
        (u, v, middle_capacity - residual[positive_id[u]][negative_id[v]])
        for u, v in sorted(edges)
        if middle_capacity > residual[positive_id[u]][negative_id[v]]
    )
    return CoverResult(left_cover, right_cover, tuple(orientations), cost, locality,
                       len(rectangles), p_total, q_total, flow)


def _subsets(points: Iterable[int]) -> tuple[frozenset[int], ...]:
    ordered = tuple(points)
    return tuple(frozenset(point for i, point in enumerate(ordered) if mask & (1 << i))
                 for mask in range(1 << len(ordered)))


def _check_case(p, q, rectangles, *, compare_orientations: bool = True) -> CoverResult:
    rectangles = tuple((frozenset(a), frozenset(b)) for a, b in rectangles)
    result = minimum_rectangle_cover(p, q, rectangles)
    edges = frozenset((u, v) for a, b in rectangles for u in a for v in b)
    brute = min(
        sum((p[u] for u in a), Fraction()) + sum((q[v] for v in b), Fraction())
        for a in _subsets(p) for b in _subsets(q)
        if all(u in a or v in b for u, v in edges)
    )
    assert result.cost == brute
    assert result.locality == sum((p[u] * q[v] for u, v in edges), Fraction())
    assert result.cost <= min(sum(p.values()), sum(q.values()))
    assert result.cost**2 <= len(rectangles) * result.locality

    def orientation_cost(bits):
        a, b = set(), set()
        for bit, (left, right) in zip(bits, rectangles, strict=True):
            (a if bit == 0 else b).update(left if bit == 0 else right)
        return sum((p[u] for u in a), Fraction()) + sum((q[v] for v in b), Fraction())

    assert orientation_cost(result.orientations) == result.cost
    if compare_orientations:
        assert min(orientation_cost(bits) for bits in product((0, 1), repeat=len(rectangles))) == brute

    row = {u: Fraction() for u in p}
    column = {v: Fraction() for v in q}
    alpha = [{u: Fraction() for u in p} for _ in rectangles]
    beta = [{v: Fraction() for v in q} for _ in rectangles]
    for u, v, amount in result.flow:
        assert (u, v) in edges and amount > 0
        row[u] += amount
        column[v] += amount
        index = next(j for j, (a, b) in enumerate(rectangles) if u in a and v in b)
        alpha[index][u] += amount
        beta[index][v] += amount
    assert all(row[u] <= p[u] for u in p)
    assert all(column[v] <= q[v] for v in q)
    assert sum(row.values()) == sum(column.values()) == result.cost
    masses = tuple(sum(a.values(), Fraction()) for a in alpha)
    assert masses == tuple(sum(b.values(), Fraction()) for b in beta)
    assert sum(masses) == result.cost
    for u in p:
        for v in q:
            packed = sum((a[u] * b[v] for a, b in zip(alpha, beta, strict=True)), Fraction())
            assert packed <= p[u] * q[v]
            if (u, v) not in edges:
                assert packed == 0
    assert result.cost**2 <= len(rectangles) * sum(t*t for t in masses)
    assert sum(t*t for t in masses) <= result.locality
    return result


def main() -> None:
    # Every multiset of up to three nonempty rectangles on a 2-by-2 domain,
    # under asymmetric, degenerate, and unnormalized rational measures.
    subsets = _subsets(range(2))[1:]
    candidates = tuple(product(subsets, repeat=2))
    families = [()]
    for count in range(1, 4):
        families.extend(combinations_with_replacement(candidates, count))
    measures = (
        {0: Fraction(1, 2), 1: Fraction(1, 2)},
        {0: Fraction(1, 3), 1: Fraction(2, 3)},
        {0: Fraction(), 1: Fraction(1)},
        {0: Fraction(2), 1: Fraction(1, 2)},
    )
    family_cases = 0
    for rectangles in families:
        for p, q in product(measures, repeat=2):
            _check_case(p, q, rectangles)
            family_cases += 1

    # Every graph on a 3-by-3 domain, represented by its singleton rectangles.
    # Vertex covers and all whole-side orientation choices are independent
    # exhaustive checks against the rational maximum-flow implementation.
    vertices = tuple(range(3))
    pairs = tuple(product(vertices, repeat=2))
    weight_pairs = (
        ({i: Fraction(1, 3) for i in vertices}, {i: Fraction(1, 3) for i in vertices}),
        (dict(enumerate((Fraction(1, 2), Fraction(1, 3), Fraction(1, 6)))),
         dict(enumerate((Fraction(1, 6), Fraction(1, 2), Fraction(1, 3))))),
    )
    graph_cases = 0
    for mask in range(1 << len(pairs)):
        rectangles = tuple(({u}, {v}) for bit, (u, v) in enumerate(pairs) if mask & (1 << bit))
        for p, q in weight_pairs:
            _check_case(p, q, rectangles)
            graph_cases += 1

    degenerate = (
        ({}, {}, ()),
        ({0: 0}, {0: 0}, (({0}, {0}),)),
        ({0: 1}, {}, (({0}, set()),)),
        ({}, {0: 1}, ((set(), {0}),)),
        ({0: Fraction(1, 2)}, {0: Fraction(3, 2)}, ((set(), {0}), ({0}, set()))),
    )
    for p, q, rectangles in degenerate:
        _check_case(p, q, rectangles)

    sharp_cases = 0
    for count in (1, 2, 3, 5):
        for epsilon in (Fraction(), Fraction(1, 7), Fraction(1, 2), Fraction(1)):
            p = {0: 1 - epsilon, **{i: epsilon / count for i in range(1, count + 1)}}
            q = p.copy()
            rectangles = tuple(({i}, {i}) for i in range(1, count + 1))
            result = _check_case(p, q, rectangles)
            assert result.cost == epsilon
            assert result.locality == epsilon**2 / count
            assert result.cost**2 == count * result.locality
            sharp_cases += 1

    invalid = (
        ({0: -1}, {0: 1}, ()),
        ({0: 0.5}, {0: 1}, ()),
        ({"u": 1}, {0: 1}, ()),
        ({0: 1}, {0: 1}, (({1}, {0}),)),
        ({0: 1}, {0: 1}, (({0}, {1}),)),
        ({0: 1}, {0: 1}, (({0},),)),
    )
    for p, q, rectangles in invalid:
        try:
            minimum_rectangle_cover(p, q, rectangles)
        except ValueError:
            pass
        else:
            raise AssertionError("Invalid geometry input was accepted")

    print(f"rectangle-multiset families={len(families)}; weighted family cases={family_cases}")
    print(f"all 3x3 graphs=512; weighted graph cases={graph_cases}")
    print(f"degenerate cases={len(degenerate)}; sharp cases={sharp_cases}; invalid inputs={len(invalid)}")
    print("Exact mincut = exhaustive weighted cover = exhaustive rectangle-side optimum")
    print("Flow-packing proof inequalities checked in every valid case")
    print("PASS: weighted rectangle-cover bound; finite explicit-domain algorithm only")


if __name__ == "__main__":
    main()
