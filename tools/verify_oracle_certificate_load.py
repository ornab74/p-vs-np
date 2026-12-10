#!/usr/bin/env python3
"""Finite minimum oracle supports and average-load entropy checks.

The source lower bound is proved analytically in the accompanying note. This
explicit-domain reference procedure enumerates supports and does not claim a
polynomial algorithm for succinct instances. Probabilities and means are exact
Fractions; only the finite logarithm comparisons use floating point.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations, product
from math import comb, e, isclose, log2

from verify_oracle_fixing import finite_weights, guard_instance, is_antichain
from verify_positive_profile_mass import analyze_support_cells
from verify_positive_profile_normal_form import prune_used_oracles
from verify_robust_clo import Circuit, Node, Rectangle, audit


TOL = 1e-10


@dataclass(frozen=True)
class LoadResult:
    circuit: Circuit
    rectangles: tuple[Rectangle, ...]
    retained_indices: tuple[int, ...]
    selection: dict[int, frozenset[int]]
    probabilities: dict[frozenset[int], Fraction]
    marginals: tuple[Fraction, ...]
    mean_load: Fraction
    mean_profile_overlap: Fraction
    locality: Fraction
    refined_locality: Fraction


def subsets(indices):
    indices = tuple(sorted(indices))
    for size in range(len(indices) + 1):
        for selected in combinations(indices, size):
            yield frozenset(selected)


def minimum_support_load(circuit, positive_weights, negative_weights, rectangles):
    """Audit, prune, and enumerate minimum-cardinality accepting supports.

    All hard points have strictly positive rational probability on their side.
    Ties are resolved lexicographically by the increasing list of indices.
    """
    p, q = finite_weights(positive_weights), finite_weights(negative_weights)
    if not p or not q or any(w <= 0 for w in (*p.values(), *q.values())):
        raise ValueError("Both hard sides need positive rational probabilities")
    if sum(p.values()) != 1 or sum(q.values()) != 1:
        raise ValueError("Each hard-side probability distribution must sum to one")
    positive, negative = frozenset(p), frozenset(q)
    if not is_antichain(positive) or not is_antichain(negative):
        raise ValueError("The hard sides must be separate antichains")
    if not audit(circuit, positive, negative, rectangles).robust:
        raise ValueError("The supplied CLO must be robust")
    pruned, promises, retained = prune_used_oracles(circuit, rectangles)
    selection = {}
    profile_mean = Fraction()
    for u in sorted(positive):
        forced = frozenset(j for j, rectangle in enumerate(promises) if u in rectangle.positive)
        profile_mean += p[u] * len(forced)
        for support in subsets(forced):
            constants = tuple(int(j in support) for j in range(pruned.oracle_count))
            if pruned.values(u, constants)[pruned.root]:
                selection[u] = support
                break
        else:
            raise RuntimeError("Robustness failed to supply an accepting support")
    analysis = analyze_support_cells(pruned, p, q, promises, selection)
    probabilities = {cell.support: cell.positive_mass for cell in analysis.cells}
    marginals = tuple(sum((p[u] for u in positive if j in selection[u]), Fraction())
                      for j in range(pruned.oracle_count))
    mean = sum((p[u] * len(selection[u]) for u in positive), Fraction())
    if mean != sum(marginals, Fraction()) or mean > profile_mean:
        raise RuntimeError("The exact load identities failed")
    return LoadResult(pruned, promises, retained, selection, probabilities,
                      marginals, mean, profile_mean,
                      analysis.locality, analysis.refined_locality)


def entropy(probabilities):
    return sum(-float(p) * log2(p) for p in probabilities if p)


def binary_entropy(p):
    return entropy((p, 1 - p))


def verify_distribution(probabilities, oracle_count):
    """Check both entropy upper bounds, with exact subset marginals and mean."""
    assert sum(probabilities.values()) == 1
    assert all(p >= 0 and support <= frozenset(range(oracle_count))
               for support, p in probabilities.items())
    marginals = tuple(sum((p for support, p in probabilities.items() if j in support), Fraction())
                      for j in range(oracle_count))
    mean = sum((p * len(support) for support, p in probabilities.items()), Fraction())
    assert mean == sum(marginals, Fraction())
    h = entropy(probabilities.values())
    sum_binary = sum(binary_entropy(p) for p in marginals)
    assert h <= sum_binary + TOL
    if oracle_count == 0:
        assert mean == h == sum_binary == 0
        return
    cardinality = {w: sum((p for support, p in probabilities.items() if len(support) == w), Fraction())
                   for w in range(oracle_count + 1)}
    conditional = sum(float(pw) * entropy(p / pw for support, p in probabilities.items()
                                       if len(support) == w)
                      for w, pw in cardinality.items() if pw)
    assert isclose(h, entropy(cardinality.values()) + conditional, abs_tol=TOL)
    cardinality_bound = log2(oracle_count + 1) + sum(
        float(pw) * log2(comb(oracle_count, w)) for w, pw in cardinality.items())
    elementary_bound = log2(oracle_count + 1) + float(mean) * log2(oracle_count)
    explicit_bound = (float(mean) + 1) * log2(oracle_count + 1)
    assert h <= cardinality_bound + TOL
    assert cardinality_bound <= elementary_bound + TOL
    assert elementary_bound <= explicit_bound + TOL
    assert sum_binary <= oracle_count * binary_entropy(mean / oracle_count) + TOL
    assert float(mean) + TOL >= max(0.0, h / log2(oracle_count + 1) - 1)
    if mean:
        assert h <= float(mean) * log2(e * oracle_count / mean) + TOL
    else:
        assert h == 0


def verify_minimality(original, p, q, rectangles, result):
    """Independently inspect all constant vectors, not the selector's subsets."""
    circuit = result.circuit
    positives, negatives = frozenset(p), frozenset(q)
    assert audit(circuit, positives, negatives, result.rectangles).robust
    evaluations = 0
    for u in positives:
        forced = {j for j, rectangle in enumerate(result.rectangles) if u in rectangle.positive}
        candidates = []
        for constants in product((0, 1), repeat=circuit.oracle_count):
            support = tuple(j for j, value in enumerate(constants) if value)
            if set(support) <= forced:
                evaluations += 1
                if circuit.values(u, constants)[circuit.root]:
                    candidates.append(support)
        expected = min(candidates, key=lambda support: (len(support), support))
        assert result.selection[u] == frozenset(expected)
        assert len(result.selection[u]) <= len(forced)
        for v in negatives:
            constants = tuple(int(j in result.selection[u]) for j in range(circuit.oracle_count))
            if circuit.values(v, constants)[circuit.root]:
                assert any(u in r.positive and v in r.negative for r in result.rectangles)
    analysis = analyze_support_cells(circuit, p, q, result.rectangles, result.selection)
    assert result.probabilities == {cell.support: cell.positive_mass for cell in analysis.cells}
    assert result.refined_locality <= result.locality
    assert result.mean_load == sum((p[u] * len(result.selection[u]) for u in positives), Fraction())
    assert result.mean_profile_overlap == sum(
        (sum((p[u] for u in r.positive), Fraction()) for r in result.rectangles), Fraction())
    assert len(result.retained_indices) == circuit.oracle_count <= len(circuit.nodes)
    verify_distribution(result.probabilities, circuit.oracle_count)
    return evaluations


def variable_load_circuit():
    """Four positives require 0,1,2,3 oracle ones; shared gates are retained."""
    nodes = [Node("oracle", (j,)) for j in range(4)]
    inputs = []
    for j in range(5):
        inputs.append(len(nodes))
        nodes.append(Node("input", (j,)))
    one = len(nodes)
    nodes.append(Node("constant", (1,)))

    def gate(kind, a, b):
        nodes.append(Node(kind, (a, b)))
        return len(nodes) - 1

    pair = gate("and", 0, 1)
    choice = gate("or", 0, 1)
    triple_a = gate("and", pair, 2)
    triple_b = gate("and", gate("and", 1, 2), 3)
    triple_choice = gate("or", triple_a, triple_b)
    terms = [gate("and", x, g) for x, g in zip(inputs, (one, choice, pair, triple_choice))]
    # This term makes the full profile accept the negative, while every
    # minimum support still rejects it. Its oracle gates share the prefix.
    all_four = gate("and", triple_a, 3)
    terms.append(gate("and", inputs[4], all_four))
    root = terms[0]
    for term in terms[1:]:
        root = gate("or", root, term)
    # Two genuinely unreachable oracle nodes exercise pruning and remapping.
    nodes.extend((Node("oracle", (4,)), Node("oracle", (5,))))
    return Circuit(5, 6, tuple(nodes), root)


def verify_variable_profiles():
    circuit = variable_load_circuit()
    positive = (1, 2, 4, 8)
    negative = frozenset({16})
    p = {u: Fraction(j + 1, 10) for j, u in enumerate(positive)}
    q = {16: Fraction(1)}
    all_supports = tuple(subsets(range(4)))
    permitted = (
        all_supports,
        tuple(s for s in all_supports if 0 in s or 1 in s),
        tuple(s for s in all_supports if {0, 1} <= s),
        tuple(s for s in all_supports if {0, 1, 2} <= s or {1, 2, 3} <= s),
    )
    cases = evaluations = 0
    for profiles in product(*permitted):
        rectangles = tuple(Rectangle(frozenset(u for u, profile in zip(positive, profiles) if j in profile),
                                     negative) for j in range(4))
        rectangles += (Rectangle(frozenset(positive), negative), Rectangle(frozenset(), negative))
        result = minimum_support_load(circuit, p, q, rectangles)
        assert result.retained_indices == (0, 1, 2, 3)
        assert result.mean_load == 2  # (0+2+6+12)/10
        assert tuple(len(result.selection[u]) for u in positive) == (0, 1, 2, 3)
        assert result.refined_locality == 0
        assert result.mean_load <= result.mean_profile_overlap
        evaluations += verify_minimality(circuit, p, q, rectangles, result)
        cases += 1
    return cases, evaluations


def verify_source_and_boundaries():
    cases = evaluations = 0
    for n, k in ((4, 3), (5, 3), (5, 4), (6, 3)):
        for guard_size in ((2, 3) if n <= 5 else (2,)):
            circuit, p, q, rectangles = guard_instance(n, k, tuple(combinations(range(n), guard_size)))
            result = minimum_support_load(circuit, p, q, rectangles)
            # The partition construction supplies exactly one forced oracle.
            assert result.mean_load == 1
            evaluations += verify_minimality(circuit, p, q, rectangles, result)
            cases += 1
    ordinary = Circuit(3, 0, (Node("input", (0,)), Node("input", (1,)), Node("or", (0, 1))), 2)
    p, q = {1: Fraction(1, 2), 2: Fraction(1, 2)}, {4: Fraction(1)}
    result = minimum_support_load(ordinary, p, q, ())
    assert result.mean_load == result.mean_profile_overlap == result.refined_locality == 0
    assert result.probabilities == {frozenset(): Fraction(1)}
    evaluations += verify_minimality(ordinary, p, q, (), result)
    cases += 1
    return cases, evaluations


def verify_entropy_families():
    cases = 0
    for r in range(7):
        supports = tuple(subsets(range(r)))
        distributions = [{s: Fraction(1, len(supports)) for s in supports}]
        for w in range(r + 1):
            layer = tuple(s for s in supports if len(s) == w)
            distributions.append({s: Fraction(1, len(layer)) for s in layer})
        independent = {}
        for support in supports:
            probability = Fraction(1)
            for j in range(r):
                theta = Fraction(j + 1, r + 2)
                probability *= theta if j in support else 1 - theta
            independent[support] = probability
        distributions.append(independent)
        for seed in range(5):
            raw = {s: 1 + ((sum(1 << j for j in s) * 7 + seed * 3) % 11) for s in supports}
            total = sum(raw.values())
            distributions.append({s: Fraction(w, total) for s, w in raw.items()})
        for distribution in distributions:
            verify_distribution(distribution, r)
            cases += 1
    # Omitting mean from the denominator of log(e R / mean) is invalid.
    rare = {frozenset(): Fraction(99, 100), frozenset({0}): Fraction(1, 100)}
    verify_distribution(rare, 1)
    assert entropy(rare.values()) > 0.01 * log2(e)
    return cases + 1


def verify_source_parameter_arithmetic():
    cases = 0
    for bits in (256, 512, 1024):
        for a in (1, 2, 4):
            for ell in (16 * a, 32 * a, 64 * a):
                k = ell * ell
                assert k <= (1 << (bits // 4))
                assert a <= Fraction(ell, 16)
                h_source = (Fraction(3 * ell, 64) + Fraction(9, 16)) * bits
                r = 1 << (bits * a)
                exact_log_bound = max(0.0, float(h_source) / log2(r + 1) - 1)
                conservative = max(Fraction(), (Fraction(3 * ell, 64) + Fraction(9, 16)) / (a + 1) - 1)
                assert exact_log_bound + TOL >= float(conservative)
                assert log2(r + 1) <= (a + 1) * bits
                assert h_source > 0
                cases += 1
    return cases


def verify_invalid():
    circuit = Circuit(2, 1, (Node("oracle", (0,)),), 0)
    p, q = {1: Fraction(1)}, {2: Fraction(1)}
    rectangles = (Rectangle(frozenset(p), frozenset(q)),)
    fixtures = (
        (circuit, {}, q, rectangles),
        (circuit, p, {}, rectangles),
        (circuit, {1: Fraction()}, q, rectangles),
        (circuit, {1: Fraction(1, 2)}, q, rectangles),
        (circuit, p, {2: Fraction(2)}, rectangles),
        (circuit, {1: -1}, q, rectangles),
        (circuit, {1: 1.0}, q, rectangles),
        (circuit, p, q, ()),
        (circuit, p, q, (Rectangle(frozenset(), frozenset(q)),)),
        (circuit, {0: Fraction(1, 2), 1: Fraction(1, 2)}, q, rectangles),
        (circuit, p, {0: Fraction(1, 2), 2: Fraction(1, 2)}, rectangles),
    )
    for args in fixtures:
        try:
            minimum_support_load(*args)
        except ValueError:
            pass
        else:
            raise AssertionError("Invalid load instance was accepted")
    return len(fixtures)


def main():
    variable, vector_checks = verify_variable_profiles()
    source, source_checks = verify_source_and_boundaries()
    entropy_cases = verify_entropy_families()
    arithmetic = verify_source_parameter_arithmetic()
    rejected = verify_invalid()
    print(f"Minimum supports: {variable} varying-profile shared-DAG cases; "
          f"{vector_checks} independent constant-vector evaluations.")
    print(f"Source/zero-oracle cases: {source}; {source_checks} independent evaluations.")
    print(f"Exact-rational entropy distributions: {entropy_cases}; "
          f"conditional source parameter cases: {arithmetic}; invalid inputs rejected: {rejected}.")
    print("Finite support checks passed; asymptotic average-load bounds rely on the proved source premise.")


if __name__ == "__main__":
    main()
