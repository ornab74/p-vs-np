#!/usr/bin/env python3
"""Finite checks for locality-preserving covers by constant-fixed guards.

The reference optimizer enumerates constants and is intentionally exponential.
The Set Cover reduction is polynomial; it is about a supplied outer DAG, not
minimum circuit size, the source CLIQUE domains, or a resolution of P versus NP.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations, product

from verify_oracle_fixing import fix_oracles, is_antichain, product_mass
from verify_robust_clo import Circuit, Node, Rectangle, audit, check_certificate


@dataclass(frozen=True)
class Guard:
    constants: tuple[int, ...]
    positive: frozenset[int]
    negative: frozenset[int]
    eligible: frozenset[int]


@dataclass(frozen=True)
class GuardCover:
    circuit: Circuit
    rectangles: tuple[Rectangle, ...]
    constants: tuple[tuple[int, ...], ...]


@dataclass(frozen=True)
class SetCoverInstance:
    universe_size: int
    sets: tuple[frozenset[int], ...]
    circuit: Circuit
    positive: frozenset[int]
    negative: frozenset[int]
    rectangles: tuple[Rectangle, ...]
    dummy_negative_count: int


def rectangle_union(rectangles):
    return frozenset((u, v) for r in rectangles for u in r.positive for v in r.negative)


def validate_cover_input(circuit, positive, negative, rectangles):
    """Polynomial validation of the explicit, separately antichain problem."""
    if not positive or not negative:
        raise ValueError("Both hard sides must be nonempty")
    if not is_antichain(positive) or not is_antichain(negative):
        raise ValueError("Each hard side must be an antichain")
    if not audit(circuit, positive, negative, rectangles).robust:
        raise ValueError("The supplied CLO must be robust for its promises")


def evaluate_guard(circuit, positive, negative, rectangles, constants):
    """Evaluate a fixed DAG and check pairwise containment in the old union.

    The caller validates the common CLO specification once. Constants are
    independently validated by fix_oracles on every call.
    """
    constants = tuple(constants)
    fixed = fix_oracles(circuit, constants)
    accepted_positive = frozenset(u for u in positive if fixed.values(u, ())[fixed.root])
    accepted_negative = frozenset(v for v in negative if fixed.values(v, ())[fixed.root])
    original = rectangle_union(rectangles)
    eligible = frozenset(u for u in accepted_positive
                         if all((u, v) in original for v in accepted_negative))
    return Guard(constants, accepted_positive, accepted_negative, eligible)


def check_cover_certificate(circuit, positive, negative, rectangles, constants, threshold):
    """Check a polynomial witness: at most min(threshold, |U|) Boolean vectors."""
    validate_cover_input(circuit, positive, negative, rectangles)
    if type(threshold) is not int or threshold < 0:
        raise ValueError("The cover threshold must be a nonnegative integer")
    constants = tuple(tuple(c) for c in constants)
    if len(constants) > min(threshold, len(positive)):
        raise ValueError("The witness has too many vectors")
    guards = tuple(evaluate_guard(circuit, positive, negative, rectangles, c) for c in constants)
    if frozenset(u for guard in guards for u in guard.eligible) != positive:
        raise ValueError("Eligible sets do not cover the positive hard side")
    return guards


def positive_profile_constants(positive, rectangles):
    return tuple(sorted({tuple(int(u in r.positive) for r in rectangles) for u in positive}))


def compile_guard_cover(circuit, positive, negative, rectangles, constants):
    """Build an actual robust A_1 CLO from a supplied eligible cover.

    Empty first-assignment cells are discarded. Each remaining guard is a
    copy of the fixed original DAG, preserving internal sharing. Equal input
    and constant sources are merged across copies to meet the source-label
    convention; unreachable nodes are then pruned. Both operations can only
    reduce the source-inclusive upper bound.
    """
    validate_cover_input(circuit, positive, negative, rectangles)
    guards = tuple(evaluate_guard(circuit, positive, negative, rectangles, c) for c in constants)
    remaining = set(positive)
    active = []
    for guard in guards:
        cell = frozenset(remaining & guard.eligible)
        if cell:
            active.append((guard, cell))
            remaining.difference_update(cell)
    if remaining:
        raise ValueError("Eligible sets do not cover the positive hard side")

    nodes, new_rectangles, used_constants, branches = [], [], [], []
    sources = {}
    for oracle_index, (guard, cell) in enumerate(active):
        fixed = fix_oracles(circuit, guard.constants)
        mapping = {}
        for old_index, node in enumerate(fixed.nodes):
            if node.kind in {"input", "constant"}:
                if node not in sources:
                    sources[node] = len(nodes)
                    nodes.append(node)
                mapping[old_index] = sources[node]
            else:
                nodes.append(Node(node.kind, tuple(mapping[child] for child in node.args)))
                mapping[old_index] = len(nodes) - 1
        guard_root = mapping[fixed.root]
        nodes.append(Node("oracle", (oracle_index,)))
        oracle_node = len(nodes) - 1
        nodes.append(Node("and", (guard_root, oracle_node)))
        branches.append(len(nodes) - 1)
        new_rectangles.append(Rectangle(cell, guard.negative))
        used_constants.append(guard.constants)
    root = branches[0]
    for branch in branches[1:]:
        nodes.append(Node("or", (root, branch)))
        root = len(nodes) - 1
    needed, pending = set(), [root]
    while pending:
        current = pending.pop()
        if current in needed:
            continue
        needed.add(current)
        if nodes[current].kind in {"and", "or"}:
            pending.extend(nodes[current].args)
    renumber = {old: new for new, old in enumerate(sorted(needed))}
    kept_nodes = tuple(Node(nodes[old].kind, tuple(renumber[child] for child in nodes[old].args))
                       if nodes[old].kind in {"and", "or"} else nodes[old]
                       for old in sorted(needed))
    result = Circuit(circuit.width, len(active), kept_nodes, renumber[root])
    return GuardCover(result, tuple(new_rectangles), tuple(used_constants))


def minimum_guard_cover(circuit, positive, negative, rectangles):
    """Exponential finite reference optimizer; not a polynomial algorithm."""
    validate_cover_input(circuit, positive, negative, rectangles)
    points = tuple(sorted(positive))
    options = []
    for constants in product((0, 1), repeat=circuit.oracle_count):
        guard = evaluate_guard(circuit, positive, negative, rectangles, constants)
        mask = sum(1 << index for index, u in enumerate(points) if u in guard.eligible)
        if mask:
            options.append((mask, constants))
    full = (1 << len(points)) - 1
    best = {0: ()}
    for mask in range(full + 1):
        if mask not in best:
            continue
        for option, constants in options:
            union = mask | option
            if union == mask:
                continue
            chosen = best[mask] + (constants,)
            if union not in best or len(chosen) < len(best[union]):
                best[union] = chosen
    if full not in best:
        raise AssertionError("Exact positive profiles should always provide a feasible cover")
    return best[full]


def build_set_cover_instance(universe_size, sets, *, dummy_negative_count=0):
    if type(universe_size) is not int or universe_size < 1:
        raise ValueError("The universe size must be a positive integer")
    if type(dummy_negative_count) is not int or dummy_negative_count < 0:
        raise ValueError("The dummy negative count must be a nonnegative integer")
    sets = tuple(frozenset(s) for s in sets)
    if not sets:
        raise ValueError("At least one set is required")
    if any(type(e) is not int or not 0 <= e < universe_size for s in sets for e in s):
        raise ValueError("Set elements must be in-range integer indices")
    if frozenset(e for s in sets for e in s) != frozenset(range(universe_size)):
        raise ValueError("Every universe element must occur in some set")
    m, n = universe_size, len(sets)
    positive = frozenset(1 << e for e in range(m))
    negative = frozenset(1 << (m + j) for j in range(n + dummy_negative_count))
    rectangles = tuple(Rectangle(frozenset(1 << e for e in s), frozenset({1 << (m + j)}))
                       for j, s in enumerate(sets))
    nodes = [Node("input", (i,)) for i in range(m + n)]
    oracle_nodes = []
    for j in range(n):
        nodes.append(Node("oracle", (j,)))
        oracle_nodes.append(len(nodes) - 1)

    def gate(kind, left, right):
        nodes.append(Node(kind, (left, right)))
        return len(nodes) - 1

    branches = []
    for e in range(m):
        incident = [oracle_nodes[j] for j, s in enumerate(sets) if e in s]
        root = incident[0]
        for oracle in incident[1:]:
            root = gate("or", root, oracle)
        branches.append(gate("and", e, root))
    for j in range(n):
        branches.append(gate("and", m + j, oracle_nodes[j]))
    root = branches[0]
    for branch in branches[1:]:
        root = gate("or", root, branch)
    circuit = Circuit(m + n + dummy_negative_count, n, tuple(nodes), root)
    return SetCoverInstance(m, sets, circuit, positive, negative, rectangles, dummy_negative_count)


def minimum_set_cover(instance):
    """Independent brute force over subfamilies of the original input sets."""
    universe = frozenset(range(instance.universe_size))
    for size in range(len(instance.sets) + 1):
        for chosen in combinations(range(len(instance.sets)), size):
            if frozenset(e for j in chosen for e in instance.sets[j]) == universe:
                return chosen
    raise AssertionError("The input is covered by its full set family")


def easy_separator(instance):
    nodes = [Node("input", (e,)) for e in range(instance.universe_size)]
    root = 0
    for e in range(1, instance.universe_size):
        nodes.append(Node("or", (root, e)))
        root = len(nodes) - 1
    return Circuit(instance.circuit.width, 0, tuple(nodes), root)


def verify_compilation(circuit, positive, negative, rectangles, constants):
    compiled = compile_guard_cover(circuit, positive, negative, rectangles, constants)
    active = len(compiled.constants)
    assert 1 <= active <= min(len(constants), len(positive))
    assert len(compiled.circuit.nodes) <= active * (len(circuit.nodes) + 3) - 1
    ordinary_sources = [node for node in compiled.circuit.nodes if node.kind in {"input", "constant"}]
    assert len(ordinary_sources) == len(set(ordinary_sources))
    assert len(ordinary_sources) <= circuit.width + 2
    oracle_sources = [node.args[0] for node in compiled.circuit.nodes if node.kind == "oracle"]
    assert sorted(oracle_sources) == list(range(active))
    has_parent = {child for node in compiled.circuit.nodes if node.kind in {"and", "or"}
                  for child in node.args}
    assert set(range(len(compiled.circuit.nodes))) - has_parent == {compiled.circuit.root}
    assert all(sum(u in r.positive for r in compiled.rectangles) == 1 for u in positive)
    assert rectangle_union(compiled.rectangles) <= rectangle_union(rectangles)
    result = audit(compiled.circuit, positive, negative, compiled.rectangles)
    assert result.robust
    check_certificate(compiled.circuit, positive, negative, compiled.rectangles,
                      result.labels, literal_promises=True)
    p_total = sum(range(1, len(positive) + 1))
    q_total = sum(range(1, len(negative) + 1))
    p = {u: Fraction(i, p_total) for i, u in enumerate(sorted(positive), 1)}
    q = {v: Fraction(i, q_total) for i, v in enumerate(sorted(negative), 1)}
    assert product_mass(p, q, compiled.rectangles) <= product_mass(p, q, rectangles)
    return compiled


def verify_set_cover_instance(instance):
    m, n = instance.universe_size, len(instance.sets)
    circuit, positive, negative, rectangles = (instance.circuit, instance.positive,
                                               instance.negative, instance.rectangles)
    incidences = sum(map(len, instance.sets))
    assert is_antichain(positive | negative)
    assert all(point.bit_count() == 1 for point in positive | negative)
    audited = audit(circuit, positive, negative, rectangles)
    assert audited.robust
    check_certificate(circuit, positive, negative, rectangles, audited.labels, literal_promises=True)
    assert len(circuit.nodes) == incidences + 2*m + 4*n - 1
    assert circuit.width == m + n + instance.dummy_negative_count
    p = {u: Fraction(1, m) for u in positive}
    q = {v: Fraction(1, len(negative)) for v in negative}
    assert product_mass(p, q, rectangles) == Fraction(incidences, m * len(negative))
    assert len(rectangle_union(rectangles)) == incidences
    assignments = 0
    for constants in product((0, 1), repeat=n):
        selected = tuple(j for j, bit in enumerate(constants) if bit)
        guard = evaluate_guard(circuit, positive, negative, rectangles, constants)
        expected_positive = frozenset(1 << e for j in selected for e in instance.sets[j])
        expected_negative = frozenset(1 << (m + j) for j in selected)
        expected_eligible = frozenset(1 << e for e in range(m)
                                      if selected and all(e in instance.sets[j] for j in selected))
        assert guard.positive == expected_positive
        assert guard.negative == expected_negative
        assert guard.eligible == expected_eligible
        for j in selected:
            singleton = tuple(int(i == j) for i in range(n))
            one_guard = evaluate_guard(circuit, positive, negative, rectangles, singleton)
            assert one_guard.eligible == frozenset(1 << e for e in instance.sets[j])
            assert guard.eligible <= one_guard.eligible
        assignments += 1

    set_optimum = len(minimum_set_cover(instance))
    constants = minimum_guard_cover(circuit, positive, negative, rectangles)
    assert len(constants) == set_optimum
    check_cover_certificate(circuit, positive, negative, rectangles, constants, set_optimum)
    for threshold in range(n + 1):
        try:
            check_cover_certificate(circuit, positive, negative, rectangles, constants, threshold)
            accepted = True
        except ValueError:
            accepted = False
        assert accepted == (set_optimum <= threshold)
    optimal = verify_compilation(circuit, positive, negative, rectangles, constants)
    assert len(optimal.constants) == set_optimum
    profiles = positive_profile_constants(positive, rectangles)
    check_cover_certificate(circuit, positive, negative, rectangles, profiles, len(positive))
    verify_compilation(circuit, positive, negative, rectangles, profiles)
    for u in positive:
        profile = tuple(int(u in r.positive) for r in rectangles)
        assert u in evaluate_guard(circuit, positive, negative, rectangles, profile).eligible
    ordinary = easy_separator(instance)
    assert len(ordinary.nodes) == 2*m - 1
    assert audit(ordinary, positive, negative, ()).robust
    return assignments, n + 1


def verify_all_small_set_systems():
    cases = assignments = decisions = 0
    for m in (1, 2, 3):
        for n in (1, 2, 3):
            for row_masks in product(range(1, 1 << n), repeat=m):
                sets = tuple(frozenset(e for e, mask in enumerate(row_masks) if mask & (1 << j))
                             for j in range(n))
                instance = build_set_cover_instance(m, sets)
                tested, thresholds = verify_set_cover_instance(instance)
                cases += 1
                assignments += tested
                decisions += thresholds
    assert (cases, assignments, decisions) == (441, 3354, 1719)
    return cases, assignments, decisions


def verify_padding():
    systems = (
        (1, ({0},)),
        (3, ({0, 1}, {1, 2})),
        (3, ({0}, {1}, {2}, set())),
        (4, ({0, 1}, {1, 2}, {2, 3}, {0, 3})),
    )
    cases = assignments = decisions = 0
    for m, sets in systems:
        base = build_set_cover_instance(m, sets)
        base_optimum = len(minimum_set_cover(base))
        for padding in (1, 5, 17):
            instance = build_set_cover_instance(m, sets, dummy_negative_count=padding)
            tested, thresholds = verify_set_cover_instance(instance)
            assert instance.circuit.nodes == base.circuit.nodes
            assert instance.rectangles == base.rectangles
            assert len(minimum_guard_cover(instance.circuit, instance.positive,
                                           instance.negative, instance.rectangles)) == base_optimum
            cases += 1
            assignments += tested
            decisions += thresholds
    assert (cases, assignments, decisions) == (12, 114, 45)
    return cases, assignments, decisions


def verify_general_cases():
    # The hard sides are separately antichains but their union is not. The
    # ordinary guards already reject all negatives, so one constant vector
    # covers both positives despite their distinct exact promise profiles.
    positive, negative = frozenset({3, 5}), frozenset({1, 2})
    rectangles = (Rectangle(frozenset({3}), frozenset({1})),
                  Rectangle(frozenset({5}), frozenset({2})))
    nodes = (Node("input", (0,)), Node("input", (1,)), Node("input", (2,)),
             Node("oracle", (0,)), Node("oracle", (1,)),
             Node("and", (0, 1)), Node("and", (0, 2)),
             Node("and", (5, 3)), Node("and", (6, 4)), Node("or", (7, 8)))
    circuit = Circuit(3, 2, nodes, 9)
    assert not is_antichain(positive | negative)
    assert len(positive_profile_constants(positive, rectangles)) == 2
    constants = minimum_guard_cover(circuit, positive, negative, rectangles)
    assert constants == ((1, 1),)
    guard = evaluate_guard(circuit, positive, negative, rectangles, constants[0])
    assert guard.eligible == positive and not guard.negative
    compiled = verify_compilation(circuit, positive, negative, rectangles, constants)
    assert not rectangle_union(compiled.rectangles)
    verify_compilation(circuit, positive, negative, rectangles,
                       positive_profile_constants(positive, rectangles))

    # A robust ordinary circuit has R=0 and one empty constant vector; an
    # empty list of vectors is a different object and does not cover U.
    ordinary = fix_oracles(circuit, (1, 1))
    assert minimum_guard_cover(ordinary, positive, negative, ()) == ((),)
    verify_compilation(ordinary, positive, negative, (), ((),))

    # Constants zero can have a nonempty eligible set in a general DAG. The
    # special empty-support conclusion belongs only to the Set Cover gadget.
    with_unused_oracle = Circuit(ordinary.width, 1,
                                 ordinary.nodes + (Node("oracle", (0,)),), ordinary.root)
    unused_promises = (Rectangle(positive, negative),)
    zero = evaluate_guard(with_unused_oracle, positive, negative, unused_promises, (0,))
    assert zero.eligible == positive and not zero.negative
    duplicated = verify_compilation(with_unused_oracle, positive, negative, unused_promises,
                                    ((0,), (0,), (1,)))
    assert duplicated.constants == ((0,),)
    return 4


def verify_invalid_inputs():
    cases = 0

    def rejects(operation):
        nonlocal cases
        try:
            operation()
        except ValueError:
            cases += 1
        else:
            raise AssertionError("Invalid input was accepted")

    for m, sets, padding in ((0, ({0},), 0), (True, ({0},), 0), (1, (), 0),
                             (2, ({0},), 0), (1, ({1},), 0), (1, ({False},), 0),
                             (1, ({0},), -1), (1, ({0},), True)):
        rejects(lambda m=m, sets=sets, padding=padding: build_set_cover_instance(
            m, sets, dummy_negative_count=padding))
    instance = build_set_cover_instance(2, ({0}, {1}))
    args = (instance.circuit, instance.positive, instance.negative, instance.rectangles)
    for constants in ((), (1,), (1, 0, 1), (1, 2), (True, 0)):
        rejects(lambda constants=constants: evaluate_guard(*args, constants))
    for constants, threshold in (((), 0), (((0, 0),), 1), (((1, 1),), 1),
                                  (((1, 0), (0, 1)), 1), (((1, 0), (0, 1)), -1),
                                  (((1, 0), (0, 1)), True),
                                  (((1, 0), (0, 1), (1, 0)), 3)):
        rejects(lambda constants=constants, threshold=threshold: check_cover_certificate(
            *args, constants, threshold))
    rejects(lambda: compile_guard_cover(*args, ((1, 1),)))
    rejects(lambda: compile_guard_cover(*args, ()))
    rejects(lambda: validate_cover_input(instance.circuit, frozenset(),
                                         instance.negative, instance.rectangles))
    rejects(lambda: validate_cover_input(Circuit(3, 0, (Node("input", (0,)),), 0),
                                         frozenset({1, 3}), frozenset({4}), ()))
    rejects(lambda: validate_cover_input(Circuit(2, 0, (Node("constant", (0,)),), 0),
                                         frozenset({1}), frozenset({2}), ()))
    assert cases == 25
    return cases


def main():
    cases, assignments, decisions = verify_all_small_set_systems()
    padded, padded_assignments, padded_decisions = verify_padding()
    general = verify_general_cases()
    invalid = verify_invalid_inputs()
    print(f"PASS: {cases} covering incidence systems; {assignments} constant vectors; "
          f"{decisions} cover thresholds")
    print(f"PASS: {padded} uniform padding cases; {padded_assignments} constant vectors; "
          f"{padded_decisions} cover thresholds")
    print(f"PASS: actual robust A_1 guard DAGs, exact source counts, locality containment, "
          f"{general} general fixtures, and {invalid} invalid inputs")


if __name__ == "__main__":
    main()
