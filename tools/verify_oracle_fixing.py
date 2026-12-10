#!/usr/bin/env python3
"""Constant fixing of robust local oracles with exact finite error certificates.

All domains, promises, and nonnegative rational measures are explicitly listed.
This checks and transforms a supplied CLO; it does not synthesize one from an
unrestricted circuit or enumerate succinct hard domains efficiently.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations, product
from typing import Mapping

from verify_rectangle_vertex_cover import CoverResult, minimum_rectangle_cover
from verify_robust_clo import Circuit, Node, Rectangle, audit, below


@dataclass(frozen=True)
class FixingResult:
    fixed_circuit: Circuit
    constants: tuple[int, ...]
    cover: CoverResult
    original_locality: Fraction
    false_negatives: frozenset[int]
    false_positives: frozenset[int]
    false_negative_mass: Fraction
    false_positive_mass: Fraction

    @property
    def total_error(self) -> Fraction:
        return self.false_negative_mass + self.false_positive_mass


def finite_weights(weights: Mapping[int, int | Fraction]) -> dict[int, Fraction]:
    """Keep supplied masses exactly; in particular, do not renormalize subsets."""
    if any(not isinstance(w, (int, Fraction)) or w < 0 for w in weights.values()):
        raise ValueError("Weights must be nonnegative integers or Fractions")
    return {point: Fraction(weight) for point, weight in weights.items()}


def is_antichain(points: frozenset[int]) -> bool:
    return all(not below(a, b) and not below(b, a) for a, b in combinations(points, 2))


def forced_closures(
    positive: frozenset[int], negative: frozenset[int],
    rectangles: tuple[Rectangle, ...],
) -> tuple[Rectangle, ...]:
    """Forced oracle values within the hard sides, not revised locality claims."""
    return tuple(Rectangle(
        frozenset(u for u in positive if any(below(a, u) for a in r.positive)),
        frozenset(v for v in negative if any(below(v, b) for b in r.negative)),
    ) for r in rectangles)


def product_mass(
    positive_weights: Mapping[int, Fraction], negative_weights: Mapping[int, Fraction],
    rectangles: tuple[Rectangle, ...],
) -> Fraction:
    return sum((pu * pv for u, pu in positive_weights.items()
                for v, pv in negative_weights.items()
                if any(u in r.positive and v in r.negative for r in rectangles)), Fraction())


def fix_oracles(circuit: Circuit, constants: tuple[int, ...]) -> Circuit:
    """Replace each oracle source by one constant node, preserving DAG size."""
    if len(constants) != circuit.oracle_count or any(type(c) is not int or c not in (0, 1) for c in constants):
        raise ValueError("Exactly one Boolean integer is required per oracle")
    nodes = tuple(Node("constant", (constants[n.args[0]],)) if n.kind == "oracle" else n
                  for n in circuit.nodes)
    return Circuit(circuit.width, 0, nodes, circuit.root)


def error_sets(
    circuit: Circuit, positive: frozenset[int], negative: frozenset[int],
) -> tuple[frozenset[int], frozenset[int]]:
    if circuit.oracle_count:
        raise ValueError("Error evaluation requires an ordinary fixed circuit")
    return (
        frozenset(u for u in positive if circuit.values(u, ())[circuit.root] == 0),
        frozenset(v for v in negative if circuit.values(v, ())[circuit.root] == 1),
    )


def approximate_by_constants(
    circuit: Circuit,
    positive_weights: Mapping[int, int | Fraction],
    negative_weights: Mapping[int, int | Fraction],
    rectangles: tuple[Rectangle, ...],
    *, close_promises: bool = False,
) -> FixingResult:
    """Audit a supplied CLO, orient a minimum cover, and fix its oracle inputs.

    By default both hard sides must be antichains. With close_promises=True,
    the cover uses forced closures; original_locality still reports the
    supplied rectangles' product mass. Measures may be unnormalized, including
    zero weights. The certificate bounds total weighted error, not necessarily
    the smallest actual error among all constant assignments.
    """
    p, q = finite_weights(positive_weights), finite_weights(negative_weights)
    positive, negative = frozenset(p), frozenset(q)
    result = audit(circuit, positive, negative, rectangles)
    if not result.robust:
        raise ValueError("The supplied CLO is not robust")
    if not close_promises and not (is_antichain(positive) and is_antichain(negative)):
        raise ValueError("Separate antichains are required unless close_promises=True")
    guarantees = forced_closures(positive, negative, rectangles) if close_promises else rectangles
    cover = minimum_rectangle_cover(p, q, tuple((r.positive, r.negative) for r in guarantees))
    constants = tuple(cover.orientations)
    fixed = fix_oracles(circuit, constants)
    fn, fp = error_sets(fixed, positive, negative)
    fn_mass, fp_mass = sum((p[u] for u in fn), Fraction()), sum((q[v] for v in fp), Fraction())
    # These are implementation invariants, justified by the sandwich proof.
    if not fn <= cover.positive_cover or not fp <= cover.negative_cover:
        raise RuntimeError("Fixed-circuit errors escape the proved cover")
    if fn_mass + fp_mass > cover.cost or len(fixed.nodes) != len(circuit.nodes):
        raise RuntimeError("Constant fixing violated its error or size guarantee")
    return FixingResult(fixed, constants, cover, product_mass(p, q, rectangles), fn, fp, fn_mass, fp_mass)


def certified_exception_sets(
    rectangles: tuple[Rectangle, ...], constants: tuple[int, ...],
) -> tuple[frozenset[int], frozenset[int]]:
    positive = frozenset(u for r, c in zip(rectangles, constants, strict=True) if c == 0 for u in r.positive)
    negative = frozenset(v for r, c in zip(rectangles, constants, strict=True) if c == 1 for v in r.negative)
    return positive, negative


def compare_all_constants(
    circuit: Circuit, p: Mapping[int, Fraction], q: Mapping[int, Fraction],
    rectangles: tuple[Rectangle, ...], result: FixingResult,
    *, close_promises: bool = False,
) -> tuple[int, Fraction]:
    """Independent finite enumeration of actual errors and sandwich certificates."""
    positive, negative = frozenset(p), frozenset(q)
    guarantees = forced_closures(positive, negative, rectangles) if close_promises else rectangles
    count = 0
    best_certificate = best_actual = None
    for constants in product((0, 1), repeat=len(rectangles)):
        fixed = fix_oracles(circuit, constants)
        assert len(fixed.nodes) == len(circuit.nodes) and not fixed.oracle_count
        assert all(n.kind != "oracle" for n in fixed.nodes)
        fn, fp = error_sets(fixed, positive, negative)
        a, b = certified_exception_sets(guarantees, constants)
        assert fn <= a and fp <= b
        certificate = sum((p[u] for u in a), Fraction()) + sum((q[v] for v in b), Fraction())
        actual = sum((p[u] for u in fn), Fraction()) + sum((q[v] for v in fp), Fraction())
        assert actual <= certificate
        best_certificate = certificate if best_certificate is None else min(best_certificate, certificate)
        best_actual = actual if best_actual is None else min(best_actual, actual)
        count += 1
    assert best_certificate == result.cover.cost
    assert best_actual <= result.total_error <= result.cover.cost
    assert result.cover.cost <= min(sum(p.values()), sum(q.values()))
    assert result.cover.cost ** 2 <= len(rectangles) * result.cover.locality
    return count, best_actual


def guard_instance(n: int, k: int, family):
    from verify_guard_clo import build_guard_clo, coloring_counts
    clo = build_guard_clo(n, k, family, coloring_counts(n, k - 1, "onto"))
    circuit = Circuit(len(clo.edges), len(clo.rectangles),
                      tuple(Node(n.kind, n.data) for n in clo.circuit.nodes), clo.root)
    rectangles = tuple(Rectangle(*clo.rectangles[j]) for j in range(len(clo.rectangles)))
    p = {u: Fraction(1, len(clo.positives)) for u in clo.positives}
    total = sum(clo.negative_counts.values())
    q = {v: Fraction(count, total) for v, count in clo.negative_counts.items()}
    return circuit, p, q, rectangles


def sharp_instance(oracle_count: int, epsilon: Fraction):
    """A fixed-skeleton equality case with an easy different monotone circuit."""
    if oracle_count < 1 or not 0 <= epsilon <= 1:
        raise ValueError("Require R>=1 and 0<=epsilon<=1")
    width = oracle_count + 3
    positive_bit, negative_bit = oracle_count + 1, oracle_count + 2
    positive = {j: (1 << j) | (1 << positive_bit) for j in range(oracle_count + 1)}
    negative = {j: (1 << j) | (1 << negative_bit) for j in range(oracle_count + 1)}
    p = {positive[j]: epsilon / oracle_count if j else 1 - epsilon for j in positive}
    q = {negative[j]: epsilon / oracle_count if j else 1 - epsilon for j in negative}
    rectangles = tuple(Rectangle(frozenset({positive[j]}), frozenset({negative[j]}))
                       for j in range(1, oracle_count + 1))
    nodes = [Node("input", (i,)) for i in range(width)]
    nodes.append(Node("and", (0, positive_bit)))
    terms = [len(nodes) - 1]
    for j in range(1, oracle_count + 1):
        nodes.append(Node("oracle", (j - 1,)))
        nodes.append(Node("and", (j, len(nodes) - 1)))
        terms.append(len(nodes) - 1)
    root = terms[0]
    for term in terms[1:]:
        nodes.append(Node("or", (root, term)))
        root = len(nodes) - 1
    return Circuit(width, oracle_count, tuple(nodes), root), p, q, rectangles, positive_bit


def verify_sharpness() -> tuple[int, int]:
    cases = assignments = 0
    for oracle_count in (1, 2, 3, 4):
        for epsilon in (Fraction(0), Fraction(1, 5), Fraction(1, 2), Fraction(1)):
            circuit, p, q, rectangles, positive_bit = sharp_instance(oracle_count, epsilon)
            result = approximate_by_constants(circuit, p, q, rectangles)
            assert result.original_locality == epsilon**2 / oracle_count
            assert result.total_error == result.cover.cost == epsilon
            if epsilon == 0:
                assert result.false_negatives or result.false_positives
            count, best_actual = compare_all_constants(circuit, p, q, rectangles, result)
            assert best_actual == epsilon
            for constants in product((0, 1), repeat=oracle_count):
                fixed = fix_oracles(circuit, constants)
                fn, fp = error_sets(fixed, frozenset(p), frozenset(q))
                assert sum((p[u] for u in fn), Fraction()) + sum((q[v] for v in fp), Fraction()) == epsilon
            # A different ordinary one-input circuit is exact. This is a bound
            # for constant fixing of the supplied DAG, not general hardness.
            exact = Circuit(circuit.width, 0, (Node("input", (positive_bit,)),), 0)
            assert error_sets(exact, frozenset(p), frozenset(q)) == (frozenset(), frozenset())
            cases += 1
            assignments += count
    return cases, assignments


def verify_guard_cases() -> tuple[int, int]:
    instances = [
        guard_instance(n, k, combinations(range(n), s))
        for n, k, s in ((4, 3, 2), (5, 4, 2), (6, 4, 3), (5, 4, 4))
    ]
    mixed = ((0, 1), (0, 2), (1, 2), (0, 1, 2))
    instances += [guard_instance(5, 4, family) for family in (mixed, tuple(reversed(mixed)))]
    assignments = 0
    for circuit, p, q, rectangles in instances:
        result = approximate_by_constants(circuit, p, q, rectangles)
        count, best_actual = compare_all_constants(circuit, p, q, rectangles, result)
        assignments += count
        if not result.original_locality:
            assert not result.false_negatives and not result.false_positives
        print(f"guard oracle_count={len(rectangles)}: locality={result.original_locality}, "
              f"cover={result.cover.cost}, chosen error={result.total_error}, best actual error={best_actual}")
    return len(instances), assignments


def verify_boundary_regressions() -> int:
    # The circuit ignores its oracle: the minimum cover is positive, but every
    # constant assignment still has zero actual error.
    ignored = Circuit(2, 1, (Node("input", (0,)), Node("oracle", (0,))), 0)
    p, q = {1: Fraction(1)}, {2: Fraction(1)}
    rectangles = (Rectangle(frozenset(p), frozenset(q)),)
    result = approximate_by_constants(ignored, p, q, rectangles)
    assert result.cover.cost == 1 and result.total_error == 0
    compare_all_constants(ignored, p, q, rectangles, result)

    # Separate antichains suffice even though the negative lies below positive.
    ordered = Circuit(1, 1, (Node("oracle", (0,)),), 0)
    p, q = {1: Fraction(2, 3)}, {0: Fraction(1, 4)}
    rectangles = (Rectangle(frozenset(p), frozenset(q)),)
    result = approximate_by_constants(ordered, p, q, rectangles)
    assert result.cover.cost == result.total_error == Fraction(1, 4)
    assert result.original_locality == Fraction(1, 6)
    compare_all_constants(ordered, p, q, rectangles, result)

    # No oracle inputs is the exact ordinary-circuit boundary.
    ordinary = Circuit(1, 0, (Node("input", (0,)),), 0)
    result = approximate_by_constants(ordinary, {1: 1}, {0: 1}, ())
    assert result.constants == () and result.total_error == result.cover.cost == 0
    compare_all_constants(ordinary, {1: Fraction(1)}, {0: Fraction(1)}, (), result)

    # Literal promises need not capture forced values on non-antichain sides.
    circuit = Circuit(2, 1, (Node("oracle", (0,)),), 0)
    p, q = {1: Fraction(1, 2), 3: Fraction(1, 2)}, {0: Fraction(1)}
    rectangles = (Rectangle(frozenset({1}), frozenset({0})),)
    try:
        approximate_by_constants(circuit, p, q, rectangles)
    except ValueError as error:
        assert "antichains" in str(error)
    else:
        raise AssertionError("Non-antichain domain accepted without closures")
    result = approximate_by_constants(circuit, p, q, rectangles, close_promises=True)
    assert result.original_locality == Fraction(1, 2) and result.cover.locality == 1
    compare_all_constants(circuit, p, q, rectangles, result, close_promises=True)

    # Robustness is checked instead of assumed by the public transformation.
    wrong = Circuit(2, 0, (Node("constant", (1,)),), 0)
    try:
        approximate_by_constants(wrong, {1: 1}, {2: 1}, ())
    except ValueError as error:
        assert "not robust" in str(error)
    else:
        raise AssertionError("Nonrobust circuit was transformed")
    try:
        approximate_by_constants(ordinary, {1: 0.5}, {0: 1}, ())
    except ValueError as error:
        assert "Fractions" in str(error)
    else:
        raise AssertionError("Inexact floating-point measure was accepted")
    return 7


def main() -> None:
    sharp_cases, sharp_constants = verify_sharpness()
    guard_cases, guard_constants = verify_guard_cases()
    regressions = verify_boundary_regressions()
    print(f"sharp fixed-skeleton cases={sharp_cases}; constant assignments={sharp_constants}")
    print(f"actual guard DAGs={guard_cases}; constant assignments={guard_constants}")
    print(f"boundary/scope regressions={regressions}")
    print("PASS: oracle fixing and exact sandwich certificates; no unrestricted compression theorem")


if __name__ == "__main__":
    main()
