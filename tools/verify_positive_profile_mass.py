#!/usr/bin/env python3
"""Finite support-cell, locality, mass, and entropy certificates for robust CLOs.

Actual finite guard circuits test the representation and containment claims.
Conditional mass-lemma checks test their stated premise separately; they do
not upgrade small-domain parameters to an asymptotic circuit lower bound.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations, product
from math import ceil, log2
from typing import Mapping

from verify_distributional_monotone_bound import clique_mask, finite_bound
from verify_guard_clo import coloring_counts
from verify_oracle_fixing import finite_weights, fix_oracles, is_antichain, product_mass
# Preserve one shared implementation and expose the API used by this note.
from verify_positive_profile_normal_form import prune_used_oracles as prune_unused_oracles
from verify_robust_clo import Circuit, Node, Rectangle, audit, below


@dataclass(frozen=True)
class SupportCell:
    support: frozenset[int]
    positive: frozenset[int]
    negative: frozenset[int]
    positive_mass: Fraction
    negative_mass: Fraction
    guard: Circuit


@dataclass(frozen=True)
class SupportAnalysis:
    cells: tuple[SupportCell, ...]
    locality: Fraction
    refined_locality: Fraction


def analyze_support_cells(
    circuit: Circuit,
    positive_weights: Mapping[int, int | Fraction],
    negative_weights: Mapping[int, int | Fraction],
    rectangles: tuple[Rectangle, ...],
    selection: Mapping[int, frozenset[int]] | None = None,
) -> SupportAnalysis:
    """Audit a robust CLO on separate antichains and form actual fixed guards.

    Both supplied measures must be normalized and strictly positive on their
    listed domains. None selects full membership profiles. An explicit map
    must give every positive an accepting subset of its membership profile.
    This routine does not infer a directional approximation threshold.
    """
    p = finite_weights(positive_weights)
    q = finite_weights(negative_weights)
    if sum(p.values(), Fraction()) != 1 or sum(q.values(), Fraction()) != 1:
        raise ValueError("Both measures must have total mass one")
    if any(weight <= 0 for weight in (*p.values(), *q.values())):
        raise ValueError("Listed domain weights must be positive")
    positive, negative = frozenset(p), frozenset(q)
    if not is_antichain(positive) or not is_antichain(negative):
        raise ValueError("Separate antichain hard sides are required")
    if not audit(circuit, positive, negative, rectangles).robust:
        raise ValueError("The supplied CLO is not robust")
    profiles = {u: frozenset(j for j, r in enumerate(rectangles) if u in r.positive)
                for u in positive}
    selected = profiles if selection is None else dict(selection)
    if set(selected) != set(positive):
        raise ValueError("Selection must label exactly the positive domain")
    groups: dict[frozenset[int], set[int]] = {}
    for u in sorted(positive):
        support = selected[u]
        if not isinstance(support, frozenset) or not support <= profiles[u]:
            raise ValueError("Every selected support must be a frozen subset of its profile")
        ys = tuple(int(j in support) for j in range(circuit.oracle_count))
        if not circuit.values(u, ys)[circuit.root]:
            raise ValueError("The selected support does not accept its positive input")
        groups.setdefault(support, set()).add(u)
    cells = []
    for support in sorted(groups, key=lambda t: (len(t), tuple(sorted(t)))):
        group = frozenset(groups[support])
        guard = fix_oracles(circuit, tuple(int(j in support) for j in range(circuit.oracle_count)))
        accepted = frozenset(v for v in negative if guard.values(v, ())[guard.root])
        promised = frozenset(v for j in support for v in rectangles[j].negative)
        if not accepted <= promised:
            raise RuntimeError("A guard's negative set escaped the promised union")
        if any(not any(u in r.positive and v in r.negative for r in rectangles)
               for u in group for v in accepted):
            raise RuntimeError("A refined cell rectangle escaped original locality")
        cells.append(SupportCell(support, group, accepted,
                                 sum((p[u] for u in group), Fraction()),
                                 sum((q[v] for v in accepted), Fraction()), guard))
    locality = product_mass(p, q, rectangles)
    refined = sum((cell.positive_mass * cell.negative_mass for cell in cells), Fraction())
    # Compute the same refined union directly, independently of the cell sum.
    refined_pairs = {(u, v) for cell in cells for u in cell.positive for v in cell.negative}
    direct = sum((p[u] * q[v] for u, v in refined_pairs), Fraction())
    if direct != refined or refined > locality:
        raise RuntimeError("The refined-locality identity or containment failed")
    return SupportAnalysis(tuple(cells), locality, refined)


def guard_fixture(n, k, family, mode="onto"):
    """Actual source guard CLO with overlapping, full positive guard promises."""
    edges = tuple(combinations(range(n), 2))
    edge_ids = {edge: i for i, edge in enumerate(edges)}
    positive = frozenset(clique_mask(n, vertices) for vertices in combinations(range(n), k))
    counts = coloring_counts(n, k - 1, mode)
    nodes, inputs, terms, rectangles = [], {}, [], []
    for j, vertices in enumerate(family):
        mask = clique_mask(n, vertices)
        children = []
        for edge in combinations(sorted(vertices), 2):
            bit = edge_ids[edge]
            if bit not in inputs:
                inputs[bit] = len(nodes)
                nodes.append(Node("input", (bit,)))
            children.append(inputs[bit])
        if not children:
            raise ValueError("Each fixture guard needs at least two vertices")
        root = children[0]
        for child in children[1:]:
            nodes.append(Node("and", (root, child)))
            root = len(nodes) - 1
        nodes.append(Node("oracle", (j,)))
        nodes.append(Node("and", (root, len(nodes) - 1)))
        terms.append(len(nodes) - 1)
        rectangles.append(Rectangle(frozenset(u for u in positive if below(mask, u)),
                                    frozenset(v for v in counts if below(mask, v))))
    root = terms[0]
    for term in terms[1:]:
        nodes.append(Node("or", (root, term)))
        root = len(nodes) - 1
    circuit = Circuit(len(edges), len(rectangles), tuple(nodes), root)
    p = {u: Fraction(1, len(positive)) for u in positive}
    total = sum(counts.values())
    q = {v: Fraction(count, total) for v, count in counts.items()}
    rectangles = tuple(rectangles)
    assert audit(circuit, positive, frozenset(q), rectangles).robust
    return circuit, p, q, rectangles


def powerset(values):
    ordered = tuple(sorted(values))
    for size in range(len(ordered) + 1):
        for subset in combinations(ordered, size):
            yield frozenset(subset)


def accepting_choices(circuit, p, rectangles):
    """Enumerate supports, not monotone oracle truth tables."""
    choices = {}
    for u in sorted(p):
        profile = frozenset(j for j, rectangle in enumerate(rectangles) if u in rectangle.positive)
        choices[u] = tuple(t for t in powerset(profile)
                           if circuit.values(u, tuple(int(j in t) for j in range(circuit.oracle_count)))[circuit.root])
        assert choices[u]
    return choices


def dyadic_entropy(masses):
    """Exact entropy when every probability is an inverse integer power of two."""
    entropy = Fraction()
    for mass in masses:
        if mass.numerator != 1 or mass.denominator & (mass.denominator - 1):
            return None
        entropy += mass * (mass.denominator.bit_length() - 1)
    return entropy


def verify_mass_lemma(masses, betas, threshold, c, budget=None):
    """Check all subsets against the lemma, conditional on its exact premise."""
    masses, betas = tuple(masses), tuple(betas)
    assert len(masses) == len(betas) and sum(masses, Fraction()) == 1
    assert all(0 < p <= 1 and 0 <= b <= 1 for p, b in zip(masses, betas, strict=True))
    assert threshold > 0 and 0 < c <= 1
    if any(p > threshold and b < c for p, b in zip(masses, betas, strict=True)):
        raise ValueError("The heavy-cell negative-acceptance premise fails")
    nu = sum((p * b for p, b in zip(masses, betas, strict=True)), Fraction())
    budget = nu if budget is None else budget
    assert nu <= budget <= 1
    cap = min(Fraction(1), budget / c)
    light_lower = 1 - cap
    heavy = sum((p for p in masses if p > threshold), Fraction())
    assert heavy <= cap
    assert sum((p for p in masses if p <= threshold), Fraction()) >= light_lower
    counts = []
    for selected in powerset(range(len(masses))):
        mass = sum((masses[i] for i in selected), Fraction())
        assert mass <= min(1, len(selected) * threshold + cap)
        counts.append((len(selected), mass))
    for delta in (Fraction(), Fraction(1, 8), Fraction(1, 4), Fraction(1, 2), Fraction(1)):
        actual = min(size for size, mass in counts if mass >= 1 - delta)
        assert actual >= ceil(max(Fraction(), 1 - delta - cap) / threshold)
    assert len(masses) >= ceil(light_lower / threshold)
    if threshold < 1:
        entropy = sum(float(p) * log2(1 / float(p)) for p in masses)
        lower = float(light_lower) * log2(1 / float(threshold))
        assert entropy + 1e-12 >= lower
        exact = dyadic_entropy(masses)
        if exact is not None and threshold.numerator == 1 and not threshold.denominator & (threshold.denominator - 1):
            assert exact >= light_lower * (threshold.denominator.bit_length() - 1)
    return heavy, light_lower


def verify_actual_selectors():
    # Every triangle in K4 has three available edge guards. Its seven
    # nonempty subsets all accept, yielding exactly 7^4 selectors.
    circuit, p, q, rectangles = guard_fixture(4, 3, tuple(combinations(range(4), 2)))
    full = analyze_support_cells(circuit, p, q, rectangles)
    assert len(full.cells) == 4 and full.locality == Fraction(6, 7)
    assert full.refined_locality == full.locality
    choices = accepting_choices(circuit, p, rectangles)
    assert tuple(len(v) for v in choices.values()) == (7, 7, 7, 7)
    checked, strict_refinements = 0, 0
    for supports in product(*choices.values()):
        selector = dict(zip(choices, supports, strict=True))
        result = analyze_support_cells(circuit, p, q, rectangles, selector)
        masses = tuple(cell.positive_mass for cell in result.cells)
        betas = tuple(cell.negative_mass for cell in result.cells)
        assert sum(masses, Fraction()) == 1
        assert len(result.cells) <= 2 ** circuit.oracle_count
        assert sum(float(m) * log2(1 / float(m)) for m in masses) <= circuit.oracle_count + 1e-12
        strict_refinements += result.refined_locality < result.locality
        # Choose the threshold from the observed finite cells. This checks
        # the conditional mass lemma, not a source approximation estimate.
        c = Fraction(3, 4)
        threshold = max((m for m, b in zip(masses, betas, strict=True) if b < c), default=Fraction(1, 16))
        verify_mass_lemma(masses, betas, threshold, c, result.refined_locality)
        checked += 1
    assert checked == 2401 and strict_refinements > 0
    return checked, strict_refinements


def verify_boundaries_and_guards():
    cases = 0
    # Exact clique guards have no negative acceptance. All cells sit exactly
    # at A=1/4 in this conditional mass-lemma equality fixture.
    circuit, p, q, rectangles = guard_fixture(4, 3, tuple(combinations(range(4), 3)))
    result = analyze_support_cells(circuit, p, q, rectangles)
    masses = tuple(cell.positive_mass for cell in result.cells)
    betas = tuple(cell.negative_mass for cell in result.cells)
    assert masses == (Fraction(1, 4),) * 4 and betas == (Fraction(),) * 4
    assert verify_mass_lemma(masses, betas, Fraction(1, 4), Fraction(1, 4)) == (0, 1)
    assert dyadic_entropy(masses) == 2
    try:
        verify_mass_lemma(masses, betas, Fraction(1, 4) - Fraction(1, 100), Fraction(1, 4))
    except ValueError:
        cases += 1
    else:
        raise AssertionError("Strict heavy-boundary counterexample was not rejected")
    # An actual mixed guard CLO realizes sharp heavy mass nu/c=1/2.
    mixed = guard_fixture(4, 3, ((0, 1), (0, 2, 3), (1, 2, 3)))
    mixed_result = analyze_support_cells(*mixed)
    masses = tuple(cell.positive_mass for cell in mixed_result.cells)
    betas = tuple(cell.negative_mass for cell in mixed_result.cells)
    assert mixed_result.refined_locality == Fraction(2, 7)
    heavy, light = verify_mass_lemma(masses, betas, Fraction(1, 4), Fraction(4, 7))
    assert heavy == light == Fraction(1, 2)
    cases += 1
    # Make one exact guard unconditional. Its positive now has empty profile
    # and an accepting empty support; the theorem does not assume otherwise.
    nodes = tuple(Node("constant", (1,)) if node.kind == "oracle" and node.args == (0,) else node
                  for node in circuit.nodes)
    with_base = Circuit(circuit.width, circuit.oracle_count, nodes, circuit.root)
    with_base, base_rectangles, retained = prune_unused_oracles(with_base, rectangles)
    assert retained == (1, 2, 3)
    base_result = analyze_support_cells(with_base, p, q, base_rectangles)
    empty = next(cell for cell in base_result.cells if not cell.support)
    assert empty.positive_mass == Fraction(1, 4) and empty.negative_mass == 0
    verify_mass_lemma(tuple(cell.positive_mass for cell in base_result.cells),
                      tuple(cell.negative_mass for cell in base_result.cells),
                      Fraction(1, 4), Fraction(1, 4))
    cases += 1
    # Genuine finite directional parameters, evaluated on actual fixed
    # guards. The small-domain positive threshold is deliberately not
    # replaced by the smaller thresholds of the mass-lemma examples above.
    directional = 0
    for fixture in ((circuit, p, q, rectangles), mixed, (with_base, p, q, base_rectangles)):
        current, pp, qq, rr = fixture
        analysis = analyze_support_cells(current, pp, qq, rr)
        bounds = finite_bound(4, 3, 2, 30, len(current.nodes))
        c = bounds["eta"] - bounds["B"]
        assert c > 0 and bounds["A"] > 1  # Valid but vacuous on this small source.
        for cell in analysis.cells:
            acceptance = sum((pp[u] for u in pp if cell.guard.values(u, ())[cell.guard.root]), Fraction())
            assert acceptance >= cell.positive_mass
            assert acceptance <= bounds["A"] or cell.negative_mass >= c
            directional += 1
        verify_mass_lemma(tuple(cell.positive_mass for cell in analysis.cells),
                          tuple(cell.negative_mass for cell in analysis.cells),
                          bounds["A"], c, analysis.locality)
    return cases, directional


def verify_pruning():
    circuit, p, q, rectangles = guard_fixture(4, 3, tuple(combinations(range(4), 3)))
    extra = Rectangle(frozenset(p), frozenset(q))
    inflated = Circuit(circuit.width, circuit.oracle_count + 2,
                       circuit.nodes + (Node("oracle", (circuit.oracle_count,)),), circuit.root)
    inflated_rectangles = rectangles + (extra, extra)
    assert audit(inflated, frozenset(p), frozenset(q), inflated_rectangles).robust
    before = analyze_support_cells(inflated, p, q, inflated_rectangles)
    after_circuit, after_rectangles, retained = prune_unused_oracles(inflated, inflated_rectangles)
    after = analyze_support_cells(after_circuit, p, q, after_rectangles)
    assert retained == tuple(range(circuit.oracle_count))
    assert len(after_circuit.nodes) == len(circuit.nodes)
    assert before.locality == 1 and after.locality == 0
    for point in (*p, *q):
        for ys in product((0, 1), repeat=inflated.oracle_count):
            original = inflated.values(point, ys)[inflated.root]
            projected = tuple(ys[i] for i in retained)
            assert after_circuit.values(point, projected)[after_circuit.root] == original
    # An ordinary separator with unused profile bits becomes a zero-oracle
    # circuit with one empty support cell after pruning.
    ordinary = fix_oracles(circuit, (1,) * circuit.oracle_count)
    positives = tuple(sorted(p))
    bits = tuple(Rectangle(frozenset(u for i, u in enumerate(positives) if i & (1 << j)), frozenset(q))
                 for j in range(2))
    inflated_ordinary = Circuit(ordinary.width, 2, ordinary.nodes + (Node("oracle", (0,)), Node("oracle", (1,))), ordinary.root)
    old = analyze_support_cells(inflated_ordinary, p, q, bits)
    pruned, pruned_rectangles, kept = prune_unused_oracles(inflated_ordinary, bits)
    new = analyze_support_cells(pruned, p, q, pruned_rectangles)
    assert not kept and pruned.oracle_count == 0
    assert len(old.cells) == 4 and len(new.cells) == 1 and not new.cells[0].support
    assert dyadic_entropy(tuple(cell.positive_mass for cell in old.cells)) == 2
    assert dyadic_entropy(tuple(cell.positive_mass for cell in new.cells)) == 0
    return 2


def verify_conditioning():
    cases = 0
    for n, k, expected_retention in ((4, 3, Fraction(1)), (5, 4, Fraction(5, 8)),
                                      (6, 5, Fraction(130, 341))):
        # Two disjoint edges cover each (n-1)-clique in these cases and keep
        # locality strictly between zero and one on both measures.
        circuit, p, q_nc, rectangles_nc = guard_fixture(n, k, ((0, 1), (2, 3)), "nonconstant")
        counts_on = coloring_counts(n, k - 1, "onto")
        counts_nc = coloring_counts(n, k - 1, "nonconstant")
        retention = Fraction(sum(counts_on.values()), sum(counts_nc.values()))
        assert retention == expected_retention
        q_on = {v: Fraction(count, sum(counts_on.values())) for v, count in counts_on.items()}
        rectangles_on = tuple(Rectangle(r.positive, r.negative & frozenset(q_on)) for r in rectangles_nc)
        result = analyze_support_cells(circuit, p, q_on, rectangles_on)
        mu_nc = product_mass(p, q_nc, rectangles_nc)
        assert 0 < result.locality < 1 and 0 < mu_nc < 1
        assert result.locality <= mu_nc / retention
        for v in q_on:
            assert q_nc[v] == retention * q_on[v]
        retained_refined = sum((cell.positive_mass * sum((q_nc[v] for v in cell.negative), Fraction())
                               for cell in result.cells), Fraction())
        assert retained_refined == retention * result.refined_locality
        assert retained_refined <= mu_nc
        for cell in result.cells:
            for u in cell.positive:
                assert cell.support == frozenset(j for j, r in enumerate(rectangles_nc) if u in r.positive)
        # The clean source coefficient 3/4 follows at mu_nc=r_ret/16.
        assert 1 - (retention / 16) / (retention * Fraction(1, 4)) == Fraction(3, 4)
        cases += 1
    return cases


def verify_exact_mass_and_entropy():
    cases = 0
    # Dyadic distributions obtained by splitting a mass in half. Exact
    # entropy remains rational; no floating-point proof is used for them.
    distributions = {(Fraction(1),)}
    frontier = distributions.copy()
    for _ in range(4):
        new = set()
        for masses in frontier:
            for i, mass in enumerate(masses):
                new.add(tuple(sorted(masses[:i] + masses[i + 1:] + (mass / 2, mass / 2))))
        distributions |= new
        frontier = new
    for masses in sorted(distributions):
        for exponent in range(1, 5):
            threshold = Fraction(1, 2 ** exponent)
            c = Fraction(1, 4)
            # Heavy cells attain c exactly; light cells attain zero. This
            # saturates the heavy-mass bound, including strict equality at A.
            betas = tuple(c if mass > threshold else Fraction() for mass in masses)
            heavy, light_lower = verify_mass_lemma(masses, betas, threshold, c)
            assert heavy + light_lower == 1
            entropy = dyadic_entropy(masses)
            assert entropy is not None and entropy >= light_lower * exponent
            cases += 1
    # Arithmetic of the displayed source exponents, independent of testing
    # a huge graph domain or deriving a theorem from these finite samples.
    for ell in (2, 3, 5, 16, 257):
        exponent = Fraction(ell, 16) + Fraction(3, 4)
        entropy_coefficient = Fraction(3, 4) * exponent
        assert entropy_coefficient == Fraction(3 * ell, 64) + Fraction(9, 16)
    return cases


def verify_invalid_selectors():
    circuit, p, q, rectangles = guard_fixture(4, 3, tuple(combinations(range(4), 3)))
    default = {u: frozenset(j for j, r in enumerate(rectangles) if u in r.positive) for u in p}
    first = next(iter(default))
    bad_empty = dict(default)
    bad_empty[first] = frozenset()
    bad_outside = dict(default)
    bad_outside[first] = frozenset({circuit.oracle_count})
    bad_missing = dict(default)
    del bad_missing[first]
    bad_weights = {u: mass / 2 for u, mass in p.items()}
    rejected = 0
    for supplied_p, selection in ((p, bad_empty), (p, bad_outside), (p, bad_missing), (bad_weights, default)):
        try:
            analyze_support_cells(circuit, supplied_p, q, rectangles, selection)
        except ValueError:
            rejected += 1
        else:
            raise AssertionError("Invalid selector or measure was accepted")
    assert rejected == 4
    return rejected


def main():
    selectors, strict = verify_actual_selectors()
    boundary, directional = verify_boundaries_and_guards()
    pruning = verify_pruning()
    conditioning = verify_conditioning()
    mass_cases = verify_exact_mass_and_entropy()
    rejected = verify_invalid_selectors()
    print(f"PASS: {selectors} actual source accepting-support selectors; {strict} strict locality refinements")
    print(f"PASS: {boundary} threshold/empty-support checks; {directional} fixed guards with finite directional parameters")
    print(f"PASS: {pruning} unused-oracle pruning cases; {conditioning} exact source-conditioning cases")
    print(f"PASS: {mass_cases} exact dyadic mass/entropy cases; {rejected} invalid inputs rejected")
    print("Finite certificates do not prove an asymptotic or unrestricted representation theorem.")


if __name__ == "__main__":
    main()
