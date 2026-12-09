#!/usr/bin/env python3
"""Finite CLIQUE term/clause rigidity and source-domain witness checks.

The gate accounting is for fresh unshared term/clause trees with shared input
sources. It does not lower-bound a factored DAG or an arbitrary separator.
"""

from __future__ import annotations

from itertools import combinations, product
from math import comb

from verify_robust_clo import Circuit, Node, below


def edge_list(n: int) -> tuple[tuple[int, int], ...]:
    return tuple(combinations(range(n), 2))


def clique_mask(n: int, vertices) -> int:
    vertices = frozenset(vertices)
    return sum(1 << i for i, (a, b) in enumerate(edge_list(n)) if a in vertices and b in vertices)


def coloring_graph(n: int, coloring) -> int:
    return sum(1 << i for i, (a, b) in enumerate(edge_list(n)) if coloring[a] != coloring[b])


def source_domain(n: int, k: int):
    if not 3 <= k < n:
        raise ValueError("Require 3<=k<n")
    positives = {clique_mask(n, vertices): vertices for vertices in combinations(range(n), k)}
    q = k - 1
    negatives = frozenset(coloring_graph(n, coloring)
                          for coloring in product(range(q), repeat=n)
                          if len(set(coloring)) == q)
    return positives, negatives


def normalize_edge(n: int, edge) -> tuple[int, int]:
    edge = tuple(sorted(edge))
    if len(edge) != 2 or edge[0] == edge[1] or not all(0 <= v < n for v in edge):
        raise ValueError("An edge needs two distinct graph vertices")
    return edge


def positive_omission_witness(n: int, k: int, vertices, omitted_edge) -> int:
    """An onto negative containing every edge of K_vertices except omitted_edge."""
    vertices = frozenset(vertices)
    a, b = normalize_edge(n, omitted_edge)
    if not 3 <= k < n or len(vertices) != k or not vertices <= set(range(n)):
        raise ValueError("Require a k-set in the stated source range")
    if not {a, b} <= vertices:
        raise ValueError("The omitted edge must lie in the positive clique")
    coloring = [0] * n
    for color, vertex in enumerate(sorted(vertices - {a, b}), start=1):
        coloring[vertex] = color
    return coloring_graph(n, coloring)


def multipartite_parts(n: int, graph: int) -> tuple[frozenset[int], ...]:
    edges = edge_list(n)
    if type(graph) is not int or not 0 <= graph < (1 << len(edges)):
        raise ValueError("Graph mask is outside the edge cube")
    edge_id = {e: i for i, e in enumerate(edges)}
    remaining = set(range(n))
    parts = []
    while remaining:
        vertex = min(remaining)
        part = frozenset(w for w in remaining
                         if w == vertex or not graph & (1 << edge_id[tuple(sorted((vertex, w)))]))
        parts.append(part)
        remaining -= part
    coloring = [0] * n
    for color, part in enumerate(parts):
        for vertex in part:
            coloring[vertex] = color
    if coloring_graph(n, coloring) != graph:
        raise ValueError("Graph is not complete multipartite")
    return tuple(parts)


def negative_omission_witness(n: int, k: int, graph: int, omitted_edge) -> int:
    """A k-clique whose only nonedge of the source negative is omitted_edge."""
    if not 3 <= k < n:
        raise ValueError("Require 3<=k<n")
    a, b = normalize_edge(n, omitted_edge)
    parts = multipartite_parts(n, graph)
    if len(parts) != k - 1:
        raise ValueError("Witness requires exactly k-1 nonempty parts")
    part = next(part for part in parts if a in part)
    if b not in part:
        raise ValueError("The omitted literal must be a nonedge of the negative")
    vertices = {a, b} | {min(other) for other in parts if other != part}
    return clique_mask(n, vertices)


def submasks(mask: int):
    current = mask
    while True:
        yield current
        if not current:
            return
        current = (current - 1) & mask


def verify_source(n: int, k: int) -> tuple[int, int, int, int]:
    positives, negatives = source_domain(n, k)
    edges = edge_list(n)
    all_bits = (1 << len(edges)) - 1
    term_checks = clause_checks = positive_witnesses = negative_witnesses = 0
    assert len(positives) == comb(n, k)

    for u, vertices in positives.items():
        witnesses = {}
        for bit, edge in enumerate(edges):
            if u & (1 << bit):
                witness = positive_omission_witness(n, k, vertices, edge)
                assert witness in negatives
                assert u & ~witness == 1 << bit
                witnesses[bit] = witness
                positive_witnesses += 1
        useful = []
        for term in submasks(u):
            safe = all(not below(term, v) for v in negatives)
            assert safe == (term == u)
            if safe:
                useful.append(term)
            else:
                bit = ((u ^ term) & -(u ^ term)).bit_length() - 1
                assert below(term, witnesses[bit])
            term_checks += 1
        assert useful == [u]
        assert {other for other in positives if below(u, other)} == {u}

    for v in negatives:
        missing = all_bits ^ v
        witnesses = {}
        for bit, edge in enumerate(edges):
            if missing & (1 << bit):
                witness = negative_omission_witness(n, k, v, edge)
                assert witness in positives
                assert witness & missing == 1 << bit
                witnesses[bit] = witness
                negative_witnesses += 1
        useful = []
        for clause in submasks(missing):
            safe = all(bool(clause & u) for u in positives)
            assert safe == (clause == missing)
            if safe:
                useful.append(clause)
            else:
                bit = ((missing ^ clause) & -(missing ^ clause)).bit_length() - 1
                assert not clause & witnesses[bit]
            clause_checks += 1
        assert useful == [missing]
        assert {other for other in negatives if not missing & other} == {v}

    print(f"source n={n} k={k}: positives={len(positives)}, negatives={len(negatives)}, "
          f"term supports={term_checks}, clause supports={clause_checks}")
    return term_checks, clause_checks, positive_witnesses, negative_witnesses


def unshared_repair(width: int, selected: frozenset[int], *, positive: bool) -> Circuit:
    """Append fresh term/clause trees to a constant base, sharing input sources."""
    nodes = [Node("input", (i,)) for i in range(width)]
    nodes.append(Node("constant", (0 if positive else 1,)))
    root = len(nodes) - 1
    for point in sorted(selected):
        literals = [i for i in range(width) if bool(point & (1 << i)) == positive]
        assert literals
        child = literals[0]
        for literal in literals[1:]:
            nodes.append(Node("and" if positive else "or", (child, literal)))
            child = len(nodes) - 1
        nodes.append(Node("or" if positive else "and", (root, child)))
        root = len(nodes) - 1
    return Circuit(width, 0, tuple(nodes), root)


def subsets(points):
    points = tuple(sorted(points))
    for mask in range(1 << len(points)):
        yield frozenset(p for i, p in enumerate(points) if mask & (1 << i))


def verify_repair_families() -> tuple[int, int]:
    n, k = 4, 3
    positives, negatives = source_domain(n, k)
    width = comb(n, 2)
    cases = gates = 0
    for selected in subsets(positives):
        circuit = unshared_repair(width, selected, positive=True)
        accepted = {u for u in positives if circuit.values(u, ())[circuit.root]}
        assert accepted == set(selected)
        assert all(not circuit.values(v, ())[circuit.root] for v in negatives)
        cost = sum(u.bit_count() for u in selected)
        assert sum(node.kind in {"and", "or"} for node in circuit.nodes) == cost
        gates += cost
        cases += 1
    for selected in subsets(negatives):
        circuit = unshared_repair(width, selected, positive=False)
        rejected = {v for v in negatives if not circuit.values(v, ())[circuit.root]}
        assert rejected == set(selected)
        assert all(circuit.values(u, ())[circuit.root] for u in positives)
        cost = sum(width - v.bit_count() for v in selected)
        assert sum(node.kind in {"and", "or"} for node in circuit.nodes) == cost
        gates += cost
        cases += 1
    assert cases == 144
    return cases, gates


def verify_nononto_gap() -> tuple[int, int]:
    n, k = 5, 4
    positives, negatives = source_domain(n, k)
    coarse = coloring_graph(n, (0, 0, 1, 1, 1))
    refined = coloring_graph(n, (0, 1, 2, 2, 2))
    missing = ((1 << comb(n, 2)) - 1) ^ coarse
    shorter_clause = clique_mask(n, {2, 3, 4})
    assert coarse not in negatives and refined in negatives
    assert len(multipartite_parts(n, coarse)) == 2
    assert below(coarse, refined)
    assert shorter_clause.bit_count() == 3 and missing.bit_count() == 4
    assert shorter_clause != missing and below(shorter_clause, missing)
    assert all(shorter_clause & u for u in positives)
    assert not shorter_clause & coarse and not shorter_clause & refined

    invalid = (
        lambda: negative_omission_witness(n, k, coarse, (0, 1)),
        lambda: negative_omission_witness(n, k, refined, (0, 1)),
        lambda: positive_omission_witness(n, k, {0, 1, 2, 3}, (0, 4)),
    )
    for construction in invalid:
        try:
            construction()
        except ValueError:
            pass
        else:
            raise AssertionError("An invalid omission-witness request was accepted")
    return 1, len(invalid)


def main():
    parameters = ((4, 3), (5, 3), (5, 4), (6, 3), (6, 4), (6, 5))
    totals = [0, 0, 0, 0]
    for n, k in parameters:
        counts = verify_source(n, k)
        totals = [a + b for a, b in zip(totals, counts, strict=True)]
    families, gates = verify_repair_families()
    gaps, invalid = verify_nononto_gap()
    print(f"source domains={len(parameters)}; positive-support checks={totals[0]}; "
          f"negative-support checks={totals[1]}")
    print(f"positive omission witnesses={totals[2]}; negative omission witnesses={totals[3]}")
    print(f"safe repair families={families}; total direct internal gates checked={gates}")
    print(f"non-onto rigidity counterexamples={gaps}; rejected invalid witness requests={invalid}")
    print("PASS: source CLIQUE literal-certificate rigidity; no shared-DAG lower-bound claim")


if __name__ == "__main__":
    main()
