#!/usr/bin/env python3
"""Exact checks for closure locality and nonconstant-domain oracle fixing.

These are finite reference checks. Hard domains are explicitly enumerated and
the constructions do not produce an unrestricted circuit lower bound.
"""

from fractions import Fraction
from itertools import combinations
from math import comb

from verify_guard_clo import build_guard_clo, coloring_counts
from verify_oracle_fixing import approximate_by_constants, fix_oracles, forced_closures
from verify_robust_clo import Circuit, Node, Rectangle, audit, below


def probability_weights(counts):
    total = sum(counts.values())
    assert total > 0
    return {point: Fraction(count, total) for point, count in counts.items()}


def mass(weights, points):
    return sum((weights[point] for point in points), Fraction(0))


def locality(positive_weights, negative_weights, rectangles):
    return sum(
        (pu * pv for u, pu in positive_weights.items() for v, pv in negative_weights.items()
         if any(u in rectangle.positive and v in rectangle.negative for rectangle in rectangles)),
        Fraction(0),
    )


def closures(positive, negative, rectangles):
    """Independent direct definition used to check the reusable API."""
    return tuple(Rectangle(
        frozenset(u for u in positive if any(below(a, u) for a in rectangle.positive)),
        frozenset(v for v in negative if any(below(v, b) for b in rectangle.negative)),
    ) for rectangle in rectangles)


def subsets(points):
    ordered = sorted(points)
    return tuple(frozenset(point for i, point in enumerate(ordered) if bits & (1 << i))
                 for bits in range(1 << len(ordered)))


def clique_points(n, k):
    edges = tuple(combinations(range(n), 2))
    return frozenset(sum(1 << i for i, edge in enumerate(edges) if set(edge) <= set(vertices))
                     for vertices in combinations(range(n), k))


def error_masses(circuit, positive_weights, negative_weights):
    assert circuit.oracle_count == 0
    return (
        sum((weight for point, weight in positive_weights.items()
             if not circuit.values(point, ())[circuit.root]), Fraction(0)),
        sum((weight for point, weight in negative_weights.items()
             if circuit.values(point, ())[circuit.root]), Fraction(0)),
    )


def verify_cube_gap():
    point_checks = rejected_literal_calls = 0
    for width in range(1, 8):
        positive = frozenset(x for x in range(1 << width) if x & 1)
        negative = frozenset(x for x in range(1 << width) if not x & 1)
        p = {u: Fraction(1, len(positive)) for u in positive}
        q = {v: Fraction(1, len(negative)) for v in negative}
        top_negative = (1 << width) - 2
        rectangles = (Rectangle(frozenset({1}), frozenset({top_negative})),)
        circuit = Circuit(width, 1, (Node("oracle", (0,)),), 0)
        assert audit(circuit, positive, negative, rectangles).robust
        expanded = closures(positive, negative, rectangles)
        assert expanded == (Rectangle(positive, negative),)
        assert expanded == forced_closures(positive, negative, rectangles)
        original = locality(p, q, rectangles)
        assert original == Fraction(1, 4 ** (width - 1))
        assert locality(p, q, expanded) == 1
        for x in range(1 << width):
            lower = int(below(1, x))
            upper = int(not below(x, top_negative))
            assert lower == upper == (x & 1)
            point_checks += 1
        for value in (0, 1):
            fixed = fix_oracles(circuit, (value,))
            assert sum(error_masses(fixed, p, q)) == 1
        result = approximate_by_constants(circuit, p, q, rectangles, close_promises=True)
        assert result.original_locality == original
        assert result.cover.locality == result.total_error == 1
        if width > 1:
            assert result.total_error ** 2 > original
            try:
                approximate_by_constants(circuit, p, q, rectangles)
            except ValueError:
                rejected_literal_calls += 1
            else:
                raise AssertionError("Literal-only fixing accepted a non-antichain cube domain")
    print(f"cube closure-gap cases=7; extremal point identities={point_checks}; "
          f"non-antichain literal-mode rejections={rejected_literal_calls}")


def verify_clique_closures():
    rectangle_checks = union_checks = strict_growth = 0
    for n, k in ((4, 3), (5, 4), (6, 5)):
        positive = clique_points(n, k)
        p = {u: Fraction(1, len(positive)) for u in positive}
        nc_counts = coloring_counts(n, k - 1, "nonconstant")
        on_counts = coloring_counts(n, k - 1, "onto")
        negative, onto = frozenset(nc_counts), frozenset(on_counts)
        omitted = negative - onto
        q = probability_weights(nc_counts)
        retained_q = {v: q[v] for v in onto}
        r, delta = sum(retained_q.values()), mass(q, omitted)
        assert r > 0 and r + delta == 1
        assert all(not below(a, b) or a == b for a in positive for b in positive)
        # No retained hard point is below an omitted negative. This is exactly
        # the structural condition used by the zero-on-omitted extension proof.
        assert not any(below(a, b) for a in positive | onto for b in omitted)
        assert all(not below(v, b) or v == b for v in onto for b in negative)

        positive_sides = subsets(positive)
        downward = {v: frozenset(w for w in negative if below(w, v)) for v in negative}
        if (n, k) == (4, 3):
            negative_sides = subsets(negative)
        else:
            chosen = {frozenset(), negative, onto, omitted}
            chosen.update(frozenset({v}) for v in negative)
            chosen.update(downward[v] for v in onto)
            negative_sides = tuple(sorted(chosen, key=lambda side: (len(side), tuple(sorted(side)))))
        expanded_negative = {
            side: frozenset().union(*(downward[v] for v in side)) for side in negative_sides
        }
        original_mass = {side: mass(q, side) for side in negative_sides}
        expanded_mass = {side: mass(q, expanded_negative[side]) for side in negative_sides}
        retained_mass = {side: mass(q, side & onto) for side in negative_sides}
        for pos in positive_sides:
            pos_mass = mass(p, pos)
            for neg in negative_sides:
                assert expanded_negative[neg] & onto == neg & onto
                mu = pos_mass * original_mass[neg]
                mu_hat = pos_mass * expanded_mass[neg]
                mu_retained = pos_mass * retained_mass[neg]
                assert mu <= mu_hat <= mu_retained + pos_mass * delta <= mu + pos_mass * delta
                rectangle_checks += 1
                strict_growth += mu_hat > mu

        # Families with overlapping positive/negative sides check the union
        # inequality itself, without summing rectangle areas or adding R/d.
        families = {(), (Rectangle(positive, onto),),
                    (Rectangle(positive, onto), Rectangle(positive, onto))}
        for index in range(48):
            family = tuple(Rectangle(
                positive_sides[(index + 7 * j + 1) % len(positive_sides)],
                negative_sides[(3 * index + 11 * j + 1) % len(negative_sides)],
            ) for j in range(1 + index % 4))
            families.add(family)
        for rectangles in families:
            expanded = closures(positive, negative, rectangles)
            assert expanded == forced_closures(positive, negative, rectangles)
            covered_positive = frozenset().union(*(rectangle.positive for rectangle in rectangles))
            kappa = mass(p, covered_positive)
            mu = locality(p, q, rectangles)
            mu_hat = locality(p, q, expanded)
            mu_retained = locality(p, retained_q, rectangles)
            assert locality(p, retained_q, expanded) == mu_retained
            assert mu <= mu_hat <= mu_retained + kappa * delta <= mu + kappa * delta <= mu + delta
            union_checks += 1
        # Taking every onto negative makes the added-pair budget exact.
        all_onto = (Rectangle(positive, onto),)
        assert closures(positive, negative, all_onto) == (Rectangle(positive, negative),)
        assert locality(p, q, all_onto) == r
        print(f"CLIQUE closure domain n={n} k={k}: positives={len(positive)}, "
              f"nonconstant negatives={len(negative)}, retained mass={r}, omitted mass={delta}")
    print(f"single-rectangle closure checks={rectangle_checks}; strict locality increases={strict_growth}; "
          f"overlapping-union family checks={union_checks}")


def certified_guard(clo, *, retain_only_nonempty_negative=False):
    kept = [j for j, (_, neg) in clo.rectangles.items()
            if not retain_only_nonempty_negative or neg]
    index = {old: new for new, old in enumerate(kept)}
    nodes = []
    for node in clo.circuit.nodes:
        if node.kind == "oracle":
            old = node.data[0]
            node = Node("oracle", (index[old],)) if old in index else Node("constant", (1,))
        else:
            node = Node(node.kind, node.data)
        nodes.append(node)
    circuit = Circuit(len(clo.edges), len(kept), tuple(nodes), clo.root)
    rectangles = tuple(Rectangle(*clo.rectangles[j]) for j in kept)
    return circuit, rectangles


def verify_source_fixing():
    cases = []
    for n, k, guard_size in ((4, 3, 2), (5, 4, 2), (6, 5, 3), (6, 5, 4), (5, 4, 4)):
        counts = coloring_counts(n, k - 1, "nonconstant")
        clo = build_guard_clo(n, k, combinations(range(n), guard_size), counts)
        cases.append((clo, *certified_guard(clo)))
    # One nontrivial oracle remains after exact full-clique terms handle all
    # other positives. This exercises a nonvacuous source-transfer bound.
    n, k = 6, 4
    cliques = tuple(combinations(range(n), k))
    family = cliques[1:] + ((0, 1),)
    clo = build_guard_clo(n, k, family, coloring_counts(n, k - 1, "nonconstant"))
    cases.append((clo, *certified_guard(clo, retain_only_nonempty_negative=True)))

    for clo, circuit, rectangles in cases:
        p = {u: Fraction(1, len(clo.positives)) for u in clo.positives}
        q = probability_weights(clo.negative_counts)
        onto = frozenset(coloring_counts(clo.n, clo.k - 1, "onto"))
        retained_q = {v: q[v] for v in onto}  # Intentionally not normalized.
        r = sum(retained_q.values())
        delta = 1 - r
        restricted = tuple(Rectangle(rect.positive, rect.negative & onto) for rect in rectangles)
        assert audit(circuit, clo.positives, frozenset(q), rectangles).robust
        assert audit(circuit, clo.positives, onto, restricted).robust
        closed = approximate_by_constants(circuit, p, q, rectangles, close_promises=True)
        source = approximate_by_constants(circuit, p, retained_q, restricted)
        mu, mu_retained = locality(p, q, rectangles), locality(p, retained_q, rectangles)
        count = len(rectangles)
        assert source.cover.negative_mass == r
        assert source.cover.locality == mu_retained <= mu
        assert closed.total_error ** 2 <= count * closed.cover.locality
        assert source.total_error <= source.cover.cost <= r
        assert source.cover.cost ** 2 <= count * mu_retained
        alpha, beta_mass = error_masses(source.fixed_circuit, p, retained_q)
        omitted_q = {v: weight for v, weight in q.items() if v not in onto}
        omitted_error = error_masses(source.fixed_circuit, {}, omitted_q)[1]
        full_error = sum(error_masses(source.fixed_circuit, p, q))
        assert full_error == alpha + beta_mass + omitted_error
        assert alpha + beta_mass == source.total_error
        assert omitted_error <= delta
        assert full_error <= delta + source.cover.cost <= 1
        assert max(Fraction(0), full_error - delta) ** 2 <= count * mu_retained
        chosen = closed if closed.cover.cost <= delta + source.cover.cost else source
        actual = sum(error_masses(chosen.fixed_circuit, p, q))
        assert actual <= min(closed.cover.cost, delta + source.cover.cost)
        print(f"source fixing n={clo.n} k={clo.k} oracles={count}: "
              f"mu={mu}, retained mu={mu_retained}, closure mu={closed.cover.locality}, "
              f"source full error={full_error}, chosen full error={actual}")
    print(f"actual guard/source-fixing integrations={len(cases)}; two certified assignments checked per case")


def main():
    verify_cube_gap()
    verify_clique_closures()
    verify_source_fixing()
    print("PASS: closure locality and source-subprobability fixing; no unrestricted lower-bound claim")


if __name__ == "__main__":
    main()
