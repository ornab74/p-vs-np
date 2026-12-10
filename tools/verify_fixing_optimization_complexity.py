#!/usr/bin/env python3
"""Finite checks for actual-error oracle fixing and the Vertex Cover reduction.

The exponential searches are small reference checks. The reduction itself is
polynomial; it does not prove P != NP or hardness of the CLIQUE hard domain.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations, product

from verify_oracle_fixing import approximate_by_constants, error_sets, fix_oracles, product_mass
from verify_robust_clo import Circuit, Node, Rectangle, audit, check_certificate


@dataclass(frozen=True)
class FixingInstance:
    vertex_count: int
    edges: tuple[tuple[int, int], ...]
    circuit: Circuit
    positive_weights: dict[int, Fraction]
    negative_weights: dict[int, Fraction]
    rectangles: tuple[Rectangle, ...]
    active_negative_weight: Fraction
    mode: str


def build_vertex_cover_instance(vertex_count, edges, *, epsilon=None):
    """Build the explicit uniform or compact weighted reduction instance."""
    if type(vertex_count) is not int or vertex_count < 2:
        raise ValueError("Require at least two graph vertices")
    normalized = []
    for edge in edges:
        if len(edge) != 2:
            raise ValueError("Each edge must have two endpoints")
        a, b = edge
        if (type(a) is not int or type(b) is not int or a == b
                or not 0 <= a < vertex_count or not 0 <= b < vertex_count):
            raise ValueError("Edges need distinct in-range integer endpoints")
        normalized.append(tuple(sorted((a, b))))
    if not normalized or len(set(normalized)) != len(normalized):
        raise ValueError("Require a nonempty simple graph without repeated edges")
    edges = tuple(sorted(normalized))
    n, m = vertex_count, len(edges)
    if epsilon is None:
        negative_count = n * (m + 1)
        active_weight = Fraction(1, negative_count)
        q = {1 << (m + j): active_weight for j in range(negative_count)}
        mode = "uniform"
    else:
        if not isinstance(epsilon, (int, Fraction)) or not 0 < epsilon < Fraction(1, m):
            raise ValueError("Require exact rational 0<epsilon<1/m")
        epsilon = Fraction(epsilon)
        negative_count = n + 1
        active_weight = epsilon / n
        q = {1 << (m + j): active_weight for j in range(n)}
        q[1 << (m + n)] = 1 - epsilon
        mode = "weighted"
    p = {1 << j: Fraction(1, m) for j in range(m)}
    groups = [set() for _ in range(n)]
    for j, (a, _) in enumerate(edges):
        groups[a].add(1 << j)
    rectangles = tuple(Rectangle(frozenset(groups[i]), frozenset({1 << (m + i)}))
                       for i in range(n))

    nodes = [Node("input", (i,)) for i in range(m + n)]
    oracle_nodes = []
    for i in range(n):
        nodes.append(Node("oracle", (i,)))
        oracle_nodes.append(len(nodes) - 1)

    def gate(kind, left, right):
        nodes.append(Node(kind, (left, right)))
        return len(nodes) - 1

    branches = []
    for j, (a, b) in enumerate(edges):
        endpoint_or = gate("or", oracle_nodes[a], oracle_nodes[b])
        branches.append(gate("and", j, endpoint_or))
    for i in range(n):
        branches.append(gate("and", m + i, oracle_nodes[i]))
    root = branches[0]
    for branch in branches[1:]:
        root = gate("or", root, branch)
    circuit = Circuit(m + negative_count, n, tuple(nodes), root)
    return FixingInstance(n, edges, circuit, p, q, rectangles, active_weight, mode)


def actual_error(instance, constants):
    """Evaluate the supplied DAG, not the graph objective used in the proof."""
    fixed = fix_oracles(instance.circuit, tuple(constants))
    fn, fp = error_sets(fixed, frozenset(instance.positive_weights),
                       frozenset(instance.negative_weights))
    return sum((instance.positive_weights[u] for u in fn), Fraction()) + sum(
        (instance.negative_weights[v] for v in fp), Fraction())


def uncovered_edges(edges, selected):
    return sum(a not in selected and b not in selected for a, b in edges)


def easy_separator(instance):
    m = len(instance.edges)
    nodes = [Node("input", (i,)) for i in range(m)]
    root = 0
    for i in range(1, m):
        nodes.append(Node("or", (root, i)))
        root = len(nodes) - 1
    return Circuit(instance.circuit.width, 0, tuple(nodes), root)


def verify_instance(instance):
    n, m = instance.vertex_count, len(instance.edges)
    p, q, rectangles = instance.positive_weights, instance.negative_weights, instance.rectangles
    positive, negative = frozenset(p), frozenset(q)
    assert sum(p.values()) == sum(q.values()) == 1
    assert all(weight > 0 for weight in (*p.values(), *q.values()))
    assert not positive & negative
    assert all(point.bit_count() == 1 for point in positive | negative)
    assert all(sum(u in r.positive for r in rectangles) == 1 for u in positive)
    assert all(r.negative == frozenset({1 << (m + i)}) for i, r in enumerate(rectangles))
    audited = audit(instance.circuit, positive, negative, rectangles)
    assert audited.robust
    check_certificate(instance.circuit, positive, negative, rectangles, audited.labels,
                      literal_promises=True)
    assert len(instance.circuit.nodes) == 4*m + 4*n - 1
    assert product_mass(p, q, rectangles) == instance.active_negative_weight
    chosen = approximate_by_constants(instance.circuit, p, q, rectangles)
    assigned_vertices = {a for a, _ in instance.edges}
    assert chosen.cover.cost == len(assigned_vertices) * instance.active_negative_weight

    errors = []
    minimum_cover = n
    assignments = 0
    for constants in product((0, 1), repeat=n):
        selected = frozenset(i for i, bit in enumerate(constants) if bit)
        uncovered = uncovered_edges(instance.edges, selected)
        value = actual_error(instance, constants)
        expected = Fraction(uncovered, m) + len(selected) * instance.active_negative_weight
        assert value == expected
        if not uncovered:
            minimum_cover = min(minimum_cover, len(selected))
        errors.append(value)
        assignments += 1
    minimum_error = min(errors)
    assert minimum_error == minimum_cover * instance.active_negative_weight
    assert minimum_error <= chosen.total_error <= chosen.cover.cost
    for target in range(n + 1):
        threshold = target * instance.active_negative_weight
        assert any(value <= threshold for value in errors) == (minimum_cover <= target)

    easy = easy_separator(instance)
    assert len(easy.nodes) == 2*m - 1
    assert audit(easy, positive, negative, ()).robust
    return assignments, n + 1


def verify_uniform_graphs():
    graphs = assignments = decisions = 0
    for n in (2, 3, 4):
        pool = tuple(combinations(range(n), 2))
        for mask in range(1, 1 << len(pool)):
            edges = tuple(edge for i, edge in enumerate(pool) if mask & (1 << i))
            instance = build_vertex_cover_instance(n, edges)
            assert instance.active_negative_weight == Fraction(1, n * (len(edges) + 1))
            checked, thresholds = verify_instance(instance)
            graphs += 1
            assignments += checked
            decisions += thresholds
    assert (graphs, assignments, decisions) == (71, 1068, 346)
    return graphs, assignments, decisions


def verify_weighted_graphs():
    graphs = (
        (2, ((0, 1),)),
        (3, ((0, 2), (1, 2))),
        (4, ((0, 3), (1, 3), (2, 3))),
        (4, ((0, 1), (1, 2), (2, 3), (0, 3))),
        (5, ((0, 1), (1, 2), (2, 3), (3, 4), (0, 4))),
        (5, tuple(combinations(range(5), 2))),
    )
    cases = assignments = decisions = 0
    for n, edges in graphs:
        m = len(edges)
        for epsilon in (Fraction(1, 2*m), Fraction(1, 1 << (n + m + 1))):
            instance = build_vertex_cover_instance(n, edges, epsilon=epsilon)
            assert instance.circuit.width == n + m + 1
            assert instance.active_negative_weight == epsilon / n
            checked, thresholds = verify_instance(instance)
            cases += 1
            assignments += checked
            decisions += thresholds
    assert (cases, assignments, decisions) == (12, 216, 58)
    return cases, assignments, decisions


def verify_certificate_gap():
    instance = build_vertex_cover_instance(3, ((0, 2), (1, 2)))
    result = approximate_by_constants(instance.circuit, instance.positive_weights,
                                      instance.negative_weights, instance.rectangles)
    assert result.original_locality == Fraction(1, 9)
    assert result.cover.cost == result.total_error == Fraction(2, 9)
    assert actual_error(instance, (0, 0, 1)) == Fraction(1, 9)
    assert result.constants == (1, 1, 0)
    return result.cover.cost, actual_error(instance, (0, 0, 1))


def verify_rejections():
    bad = (
        (1, ((0, 0),), {}),
        (3, (), {}),
        (3, ((1, 1),), {}),
        (3, ((0, 3),), {}),
        (3, ((0, 1), (1, 0)), {}),
        (3, ((0, 2), (1, 2)), {"epsilon": Fraction(1, 2)}),
        (3, ((0, 2), (1, 2)), {"epsilon": Fraction(0)}),
        (3, ((0, 2), (1, 2)), {"epsilon": 0.125}),
    )
    for n, edges, kwargs in bad:
        try:
            build_vertex_cover_instance(n, edges, **kwargs)
        except ValueError:
            pass
        else:
            raise AssertionError("Invalid reduction input was accepted")
    return len(bad)


def main():
    uniform = verify_uniform_graphs()
    weighted = verify_weighted_graphs()
    certificate, actual = verify_certificate_gap()
    invalid = verify_rejections()
    print(f"uniform graphs={uniform[0]}; all constant assignments={uniform[1]}; decision thresholds={uniform[2]}")
    print(f"weighted instances={weighted[0]}; all constant assignments={weighted[1]}; decision thresholds={weighted[2]}")
    print(f"certificate-versus-actual gap: {certificate} > {actual}; invalid inputs={invalid}")
    print("Every instance passes robust antichain/A1/locality checks and has an easy different exact separator")
    print("PASS: finite Vertex Cover reduction checks; no P-vs-NP or CLIQUE-domain hardness claim")


if __name__ == "__main__":
    main()
