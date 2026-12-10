#!/usr/bin/env python3
"""Finite orbitwise symmetry amplification checks with exact probabilities.

The general existence theorem is proved in the accompanying note. Small
instances construct actual monotone DAGs; no large-domain exhaustive or
unrestricted-circuit claim is made.
"""

from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
from itertools import permutations
from math import comb, factorial, prod

from verify_distribution_transfer import stirling_second
from verify_negative_cleanup_hardness import clique_masks, coloring_counts, edges
from verify_oracle_fixing import fix_oracles
from verify_robust_clo import Circuit, Node, Rectangle, audit, validate


def ceil_fraction(value):
    return -(-value.numerator // value.denominator)


@dataclass(frozen=True)
class Parameters:
    positive_rate: Fraction
    maximum_negative_rate: Fraction
    gap: Fraction
    bits: int
    copies: int
    threshold: int


def amplification_parameters(positive_rate, maximum_negative_rate, hard_count):
    if not isinstance(positive_rate, (int, Fraction)) or not isinstance(maximum_negative_rate, (int, Fraction)):
        raise ValueError("Acceptance rates must be exact integers or fractions")
    p, r = Fraction(positive_rate), Fraction(maximum_negative_rate)
    if not 0 <= r < p <= 1:
        raise ValueError("Require a strictly positive orbitwise acceptance gap")
    if type(hard_count) is not int or hard_count < 2:
        raise ValueError("Two nonempty hard sides require at least two hard points")
    bits = (2 * hard_count - 1).bit_length()
    gap = p - r
    copies = ceil_fraction(2 * bits / gap**2)
    threshold = ceil_fraction(copies * (p + r) / 2)
    assert 1 <= threshold <= copies
    return Parameters(p, r, gap, bits, copies, threshold)


def binomial_tail(trials, probability, threshold, *, upper):
    numerator, denominator = probability.numerator, probability.denominator
    indices = range(threshold, trials + 1) if upper else range(threshold)
    total = sum(comb(trials, j) * numerator**j * (denominator - numerator)**(trials - j)
                for j in indices)
    return Fraction(total, denominator**trials)


def check_tail_bound(p, r, hard_count):
    parameters = amplification_parameters(p, r, hard_count)
    positive_failure = binomial_tail(parameters.copies, Fraction(p), parameters.threshold, upper=False)
    negative_failure = binomial_tail(parameters.copies, Fraction(r), parameters.threshold, upper=True)
    bound = Fraction(1, 2**parameters.bits)
    assert positive_failure <= bound and negative_failure <= bound
    assert hard_count * bound <= Fraction(1, 2)
    assert Fraction(parameters.copies) * parameters.gap**2 / 2 >= parameters.bits
    return parameters


@lru_cache(maxsize=None)
def edge_renamings(n):
    index = {edge: i for i, edge in enumerate(edges(n))}
    return tuple(tuple(index[tuple(sorted((permutation[a], permutation[b])))]
                       for a, b in edges(n))
                 for permutation in permutations(range(n)))


def pullback(point, renaming):
    return sum(1 << i for i, source in enumerate(renaming) if point & (1 << source))


def partition_shape(graph, n):
    edge_index = {edge: i for i, edge in enumerate(edges(n))}
    remaining = set(range(n))
    classes = []
    while remaining:
        vertex = min(remaining)
        block = {other for other in remaining
                 if other == vertex or not graph & (1 << edge_index[tuple(sorted((vertex, other)))])}
        classes.append(block)
        remaining -= block
    coloring = {vertex: i for i, block in enumerate(classes) for vertex in block}
    if any(bool(graph & (1 << i)) != (coloring[a] != coloring[b]) for i, (a, b) in enumerate(edges(n))):
        raise ValueError("Graph is not complete multipartite")
    return tuple(sorted(map(len, classes), reverse=True))


def orbit_size(n, shape):
    shape = tuple(shape)
    if type(n) is not int or not shape or any(type(size) is not int or size <= 0 for size in shape) or sum(shape) != n:
        raise ValueError("Part sizes must be positive integers summing to n")
    denominator = prod(factorial(size) for size in shape) * prod(factorial(count) for count in Counter(shape).values())
    result, remainder = divmod(factorial(n), denominator)
    assert remainder == 0
    return result


@lru_cache(maxsize=None)
def source_domains(n, k):
    if not 3 <= k < n:
        raise ValueError("Require source parameters 3<=k<n")
    nc, onto, _, _ = coloring_counts(n, k - 1)
    positive = frozenset(clique_masks(n, k))
    negative = frozenset(onto)
    orbits = defaultdict(set)
    for graph in negative:
        orbits[partition_shape(graph, n)].add(graph)
    return positive, negative, {shape: frozenset(points) for shape, points in orbits.items()}, nc, onto


def prune(circuit):
    needed = set()
    pending = [circuit.root]
    while pending:
        current = pending.pop()
        if current in needed:
            continue
        needed.add(current)
        node = circuit.nodes[current]
        if node.kind in {"and", "or"}:
            pending.extend(node.args)
    mapping = {old: new for new, old in enumerate(sorted(needed))}
    nodes = tuple(Node(node.kind, tuple(mapping[child] for child in node.args))
                  if node.kind in {"and", "or"} else node
                  for old, node in enumerate(circuit.nodes) if old in needed)
    return Circuit(circuit.width, circuit.oracle_count, nodes, mapping[circuit.root])


def copy_renamed_roots(circuit, renamings):
    if circuit.oracle_count:
        raise ValueError("Amplification requires an ordinary monotone circuit")
    validate(circuit, frozenset(), frozenset(), ())
    renamings = tuple(tuple(renaming) for renaming in renamings)
    if not renamings:
        raise ValueError("Require a nonempty relabeling sample")
    if any(sorted(renaming) != list(range(circuit.width)) for renaming in renamings):
        raise ValueError("Every relabeling must permute all input coordinates")
    nodes, sources, constants = [], {}, {}

    def source(kind, value):
        table = sources if kind == "input" else constants
        if value not in table:
            table[value] = len(nodes)
            nodes.append(Node(kind, (value,)))
        return table[value]

    def gate(kind, first, second):
        nodes.append(Node(kind, (first, second)))
        return len(nodes) - 1

    roots = []
    for renaming in renamings:
        mapping = {}
        for index, node in enumerate(circuit.nodes):
            if node.kind == "input":
                mapping[index] = source("input", renaming[node.args[0]])
            elif node.kind == "constant":
                mapping[index] = source("constant", node.args[0])
            else:
                mapping[index] = gate(node.kind, *(mapping[child] for child in node.args))
        roots.append(mapping[circuit.root])
    return nodes, roots, constants


def amplify(circuit, renamings, threshold):
    nodes, roots, constants = copy_renamed_roots(circuit, renamings)
    if type(threshold) is not int or not 1 <= threshold <= len(roots):
        raise ValueError("Require a valid threshold")

    def constant(value):
        if value not in constants:
            constants[value] = len(nodes)
            nodes.append(Node("constant", (value,)))
        return constants[value]

    def gate(kind, first, second):
        nodes.append(Node(kind, (first, second)))
        return len(nodes) - 1

    zero, one = constant(0), constant(1)
    previous = [one] + [zero] * threshold
    for count, root in enumerate(roots, 1):
        current = [one] + [zero] * threshold
        for need in range(1, min(count, threshold) + 1):
            term = gate("and", root, previous[need - 1])
            current[need] = gate("or", previous[need], term)
        previous = current
    result = prune(Circuit(circuit.width, 0, tuple(nodes), previous[threshold]))
    assert len(result.nodes) <= len(roots) * len(circuit.nodes) + 2 + 2 * len(roots) * threshold
    return result


def and_permuted_copies(circuit, renamings):
    nodes, roots, _ = copy_renamed_roots(circuit, renamings)
    root = roots[0]
    for other in roots[1:]:
        nodes.append(Node("and", (root, other)))
        root = len(nodes) - 1
    result = prune(Circuit(circuit.width, 0, tuple(nodes), root))
    assert len(result.nodes) <= len(roots) * (len(circuit.nodes) + 1) - 1
    return result


def target_dnf(width, targets):
    nodes = [Node("input", (i,)) for i in range(width)]

    def combine(kind, children):
        children = tuple(children)
        if not children:
            nodes.append(Node("constant", (int(kind == "and"),)))
            return len(nodes) - 1
        root = children[0]
        for child in children[1:]:
            nodes.append(Node(kind, (root, child)))
            root = len(nodes) - 1
        return root

    terms = [combine("and", (i for i in range(width) if point & (1 << i))) for point in sorted(targets)]
    root = combine("or", terms)
    return prune(Circuit(width, 0, tuple(nodes), root))


def output(circuit, point):
    return circuit.values(point, ())[circuit.root]


def verify_orbits(n, k):
    positive, negative, orbits, nc, onto = source_domains(n, k)
    q = k - 1
    assert len(negative) == stirling_second(n, q)
    assert all(value == factorial(q) for value in onto.values())
    renamings = edge_renamings(n)
    formula_checks = uniform_image_checks = 0
    for shape, points in orbits.items():
        assert len(points) == orbit_size(n, shape)
        assert Fraction(len(points), len(negative)) == Fraction(orbit_size(n, shape), stirling_second(n, q))
        images = Counter(pullback(min(points), renaming) for renaming in renamings)
        assert set(images) == set(points)
        assert set(images.values()) == {factorial(n) // len(points)}
        formula_checks += 1
        uniform_image_checks += len(renamings)
    images = Counter(pullback(min(positive), renaming) for renaming in renamings)
    assert set(images) == set(positive)
    assert set(images.values()) == {factorial(n) // len(positive)}
    uniform_image_checks += len(renamings)
    nc_by_shape = defaultdict(Counter)
    for graph, multiplicity in nc.items():
        nc_by_shape[partition_shape(graph, n)][graph] = multiplicity
    for shape, points in nc_by_shape.items():
        a = len(shape)
        colorings = factorial(q) // factorial(q - a)
        assert len(points) == orbit_size(n, shape)
        assert set(points.values()) == {colorings}
        assert Fraction(sum(points.values()), sum(nc.values())) == Fraction(orbit_size(n, shape) * colorings, q**n - q)
        formula_checks += 1
    extreme = (n - q + 1,) + (1,) * (q - 1)
    assert len(orbits[extreme]) == comb(n, q - 1)
    assert stirling_second(n, q) >= q**(n - q)
    assert Fraction(len(orbits[extreme]), len(negative)) <= Fraction(n**(q - 1), q**(n - q))
    print(f"orbits n={n} k={k}: onto shapes={len(orbits)}, nonconstant shapes={len(nc_by_shape)}, unbalanced mass={Fraction(len(orbits[extreme]),len(negative))}")
    return formula_checks, uniform_image_checks


def verify_amplification(n, k, positive_count, negative_count):
    positive, negative, orbits, _, _ = source_domains(n, k)
    extreme = (n - k + 2,) + (1,) * (k - 2)
    selected_positives = frozenset(sorted(positive)[:positive_count])
    selected_negatives = frozenset(sorted(orbits[extreme])[:negative_count])
    base = target_dnf(len(edges(n)), selected_positives | selected_negatives)
    accepted_positive = frozenset(u for u in positive if output(base, u))
    accepted_negative = frozenset(v for v in negative if output(base, v))
    assert accepted_positive == selected_positives and accepted_negative == selected_negatives
    p = Fraction(len(accepted_positive), len(positive))
    rates = {shape: Fraction(len(accepted_negative & points), len(points)) for shape, points in orbits.items()}
    r = max(rates.values())
    parameters = check_tail_bound(p, r, len(positive) + len(negative))
    renamings = edge_renamings(n)
    threshold = ceil_fraction(len(renamings) * (p + r) / 2)
    # Full-group averaging is deterministic in these small examples and uses
    # no more copies than the theorem's sufficient random-sample bound.
    assert len(renamings) <= parameters.copies
    result = amplify(base, renamings, threshold)
    assert audit(result, positive, negative, ()).robust
    points = range(1 << len(edges(n))) if n == 4 else sorted(positive | negative)
    tested = 0
    for point in points:
        direct_sum = sum(output(base, pullback(point, renaming)) for renaming in renamings)
        assert output(result, point) == int(direct_sum >= threshold)
        tested += 1
    print(f"amplified n={n} k={k}: p={p}, max orbit acceptance={r}, gap={p-r}, copies={len(renamings)}, threshold={threshold}, nodes={len(result.nodes)}")
    return tested, parameters.copies


def verify_rare_orbit():
    n, k = 9, 4
    positive, negative, orbits, _, _ = source_domains(n, k)
    extreme = (n - k + 2,) + (1,) * (k - 2)
    bad = orbits[extreme]
    base = target_dnf(len(edges(n)), positive | bad)
    assert all(output(base, u) for u in positive)
    failures = frozenset(v for v in negative if output(base, v))
    assert failures == bad
    beta = Fraction(len(bad), len(negative))
    assert beta == Fraction(36, 3025) < Fraction(1, 50)
    assert max(Fraction(len(failures & points), len(points)) for points in orbits.values()) == 1
    # A few explicit relabelings check the invariant set on actual graphs;
    # the full orbit invariance follows from the partition shape proof.
    edge_index = {edge: i for i, edge in enumerate(edges(n))}
    vertex_maps = (tuple(range(n)), tuple(reversed(range(n))), tuple(range(1, n)) + (0,))
    for permutation in vertex_maps:
        renaming = tuple(edge_index[tuple(sorted((permutation[a], permutation[b])))] for a, b in edges(n))
        assert {pullback(point, renaming) for point in bad} == set(bad)
        assert all(output(base, pullback(point, renaming)) for point in bad)
    print(f"rare whole orbit: p=1, beta={beta}, maximum orbit acceptance=1, base nodes={len(base.nodes)} (no small-base claim)")
    return len(positive) + len(negative), len(vertex_maps) * len(bad)


def verify_large_arithmetic():
    for r in (5, 6, 8):
        n, q = (2 * r)**4, r - 1
        bound = Fraction(n**(q - 1), q**(n - q))
        assert bound < Fraction(1, n**10)
        assert 5 <= q + 1 and (q + 1)**4 <= n
    return 3


def verify_one_fixing():
    n, k = 4, 3
    positive, negative, orbits, _, _ = source_domains(n, k)
    stars = sorted(orbits[(3, 1)])
    balanced = sorted(orbits[(2, 2)])
    families = (
        (frozenset(),),
        (frozenset({stars[0], balanced[0]}),),
        (frozenset({stars[0], stars[1], balanced[0]}), frozenset({stars[1], balanced[1]})),
        (frozenset(stars),),
        (negative,),
    )
    renamings = edge_renamings(n)
    amplified = boundary = comparisons = 0
    for promised_sides in families:
        covered = frozenset().union(*promised_sides)
        base = target_dnf(len(edges(n)), positive | covered)
        nodes = list(base.nodes)
        root = base.root
        for index in range(len(promised_sides)):
            oracle = len(nodes)
            nodes.append(Node("oracle", (index,)))
            nodes.append(Node("and", (root, oracle)))
            root = len(nodes) - 1
        clo = Circuit(base.width, len(promised_sides), tuple(nodes), root)
        rectangles = tuple(Rectangle(positive, side) for side in promised_sides)
        assert audit(clo, positive, negative, rectangles).robust
        fixed = fix_oracles(clo, (1,) * len(rectangles))
        assert all(output(fixed, u) for u in positive)
        failures = frozenset(v for v in negative if output(fixed, v))
        assert failures == covered
        maximum_coverage = max(Fraction(len(covered & points), len(points)) for points in orbits.values())
        if maximum_coverage == 1:
            boundary += 1
            continue
        eta = 1 - maximum_coverage
        bound = 1
        while len(negative) * maximum_coverage**bound >= 1:
            bound += 1
        rejection_sets = tuple(frozenset(v for v in negative if not output(fixed, pullback(v, renaming)))
                               for renaming in renamings)
        uncovered, chosen = set(negative), []
        while uncovered:
            gains = tuple(len(uncovered & rejected) for rejected in rejection_sets)
            assert Fraction(sum(gains), len(renamings)) >= eta * len(uncovered)
            index = max(range(len(renamings)), key=gains.__getitem__)
            assert gains[index] >= eta * len(uncovered) and gains[index] > 0
            chosen.append(renamings[index])
            uncovered -= rejection_sets[index]
        assert len(chosen) <= bound
        result = and_permuted_copies(fixed, chosen)
        assert audit(result, positive, negative, ()).robust
        for point in range(1 << base.width):
            expected = int(all(output(fixed, pullback(point, renaming)) for renaming in chosen))
            assert output(result, point) == expected
            comparisons += 1
        amplified += 1

    # Designated negative coverage is insufficient without forced closure.
    positive, negative = frozenset({3}), frozenset({0, 1})
    clo = Circuit(2, 1, (Node("oracle", (0,)),), 0)
    rectangles = (Rectangle(positive, frozenset({1})),)
    assert audit(clo, positive, negative, rectangles).robust
    fixed = fix_oracles(clo, (1,))
    assert all(output(fixed, v) for v in negative)
    assert len(rectangles[0].negative) == 1
    forced = frozenset(v for v in negative if any(v & b == v for b in rectangles[0].negative))
    assert forced == negative
    return len(families), amplified, boundary, comparisons, 1


def verify_invalid_inputs():
    ordinary = Circuit(1, 0, (Node("input", (0,)),), 0)
    oracle = Circuit(1, 1, (Node("oracle", (0,)),), 0)
    invalid = (
        lambda: amplification_parameters(Fraction(1, 2), Fraction(1, 2), 3),
        lambda: amplification_parameters(0, 0, 3),
        lambda: amplification_parameters(1, 0, 1),
        lambda: amplification_parameters(0.75, Fraction(1, 4), 3),
        lambda: orbit_size(4, (2, 0, 2)),
        lambda: orbit_size(4, (2, 1)),
        lambda: amplify(oracle, ((0,),), 1),
        lambda: amplify(ordinary, (), 1),
        lambda: amplify(ordinary, ((1,),), 1),
        lambda: amplify(ordinary, ((0,),), 0),
    )
    for call in invalid:
        try:
            call()
        except ValueError:
            pass
        else:
            raise AssertionError("Invalid orbitwise construction was accepted")
    return len(invalid)


def main():
    orbit_cases = ((4, 3), (5, 3), (5, 4), (6, 4), (7, 5))
    formulas = images = 0
    for case in orbit_cases:
        checked, uniform = verify_orbits(*case)
        formulas += checked
        images += uniform
    amplification_cases = ((4, 3, 2, 1), (4, 3, 3, 2), (5, 4, 2, 1), (5, 3, 3, 1))
    evaluated = tail_trials = 0
    for case in amplification_cases:
        tested, trials = verify_amplification(*case)
        evaluated += tested
        tail_trials += trials
    extra_tails = ((Fraction(1), Fraction(0), 2), (Fraction(1), Fraction(1, 2), 5),
                   (Fraction(1, 2), Fraction(0), 6), (Fraction(2, 3), Fraction(1, 3), 13))
    for p, r, count in extra_tails:
        tail_trials += check_tail_bound(p, r, count).copies
    rare_points, rare_images = verify_rare_orbit()
    one_fixing, and_amplified, covered_boundaries, and_comparisons, closure = verify_one_fixing()
    arithmetic = verify_large_arithmetic()
    invalid = verify_invalid_inputs()
    print(f"orbit cases={len(orbit_cases)}; exact orbit/mass formulas={formulas}; uniform orbit images={images}")
    print(f"actual amplified DAGs={len(amplification_cases)}; output comparisons={evaluated}; exact binomial-tail pairs={len(amplification_cases)+len(extra_tails)}; total binomial trial parameters={tail_trials}")
    print(f"rare-orbit hard-point checks={rare_points}; selected orbit-image checks={rare_images}; growing-family arithmetic={arithmetic}; invalid-input rejections={invalid}")
    print(f"robust all-one fixing cases={one_fixing}; AND-amplified={and_amplified}; full-orbit boundaries={covered_boundaries}; AND full-cube comparisons={and_comparisons}; negative-closure counterexamples={closure}")
    print("PASS: orbitwise symmetry amplification; global error alone does not supply the required gap")


if __name__ == "__main__":
    main()
