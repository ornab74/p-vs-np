#!/usr/bin/env python3
"""Finite checks for HYBRID_CLO_PROTOCOL_CONTRACT.md (standard library only)."""

from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations, product


@dataclass(frozen=True)
class Node:
    kind: str
    data: tuple


class Circuit:
    def __init__(self, variable_count):
        self.nodes = [Node("input", (i,)) for i in range(variable_count)]

    def add(self, kind, *data):
        self.nodes.append(Node(kind, data))
        return len(self.nodes) - 1

    def combine(self, kind, children):
        children = tuple(children)
        if not children:
            return self.add("constant", int(kind == "and"))
        result = children[0]
        for child in children[1:]:
            result = self.add(kind, result, child)
        return result

    def values(self, mask, oracles):
        result = []
        for node in self.nodes:
            if node.kind == "input":
                value = (mask >> node.data[0]) & 1
            elif node.kind == "oracle":
                value = oracles[node.data[0]]
            elif node.kind == "constant":
                value = node.data[0]
            elif node.kind == "not":
                value = 1 - result[node.data[0]]
            elif node.kind == "and":
                value = result[node.data[0]] & result[node.data[1]]
            elif node.kind == "or":
                value = result[node.data[0]] | result[node.data[1]]
            else:
                raise ValueError(node.kind)
            result.append(value)
        return result


def below(first, second):
    return first & second == first


def oracle_bounds(mask, rectangle):
    positive, negative = rectangle
    lower = int(any(below(u, mask) for u in positive))
    upper = int(not any(below(mask, v) for v in negative))
    assert lower <= upper, "Oracle constraints admit no monotone interpretation"
    return lower, upper


def check_certificate(circuit, root, positive, negative, rectangles, labels):
    assert labels[root] == (positive, negative), "Root does not certify all inputs"
    for node_id, node in enumerate(circuit.nodes):
        pos, neg = labels[node_id]
        assert pos <= positive and neg <= negative
        if node.kind == "input":
            bit = 1 << node.data[0]
            assert all(u & bit for u in pos)
            assert all(not (v & bit) for v in neg)
        elif node.kind == "oracle":
            oracle_pos, oracle_neg = rectangles[node.data[0]]
            assert pos <= oracle_pos and neg <= oracle_neg, "Invalid oracle leaf"
        elif node.kind == "constant":
            assert not (pos if node.data[0] == 0 else neg)
        else:
            assert node.kind in {"and", "or"}, "Internal circuit is not monotone"
            left_pos, left_neg = labels[node.data[0]]
            right_pos, right_neg = labels[node.data[1]]
            if node.kind == "or":
                assert pos <= left_pos | right_pos
                assert neg <= left_neg & right_neg
            else:
                assert pos <= left_pos & right_pos
                assert neg <= left_neg | right_neg


def deterministic_leaf(circuit, root, u, v):
    """First true child at OR; first false child at AND."""
    u_values, v_values = circuit.values(u, {}), circuit.values(v, {})
    node_id = root
    while circuit.nodes[node_id].kind in {"and", "or"}:
        assert u_values[node_id] == 1 and v_values[node_id] == 0
        node = circuit.nodes[node_id]
        if node.kind == "or":
            node_id = next(child for child in node.data if u_values[child] == 1)
        else:
            node_id = next(child for child in node.data if v_values[child] == 0)
    assert u_values[node_id] == 1 and v_values[node_id] == 0
    return node_id


def main():
    n, k = 4, 3
    edges = tuple(combinations(range(n), 2))
    edge_id = {edge: i for i, edge in enumerate(edges)}
    cliques = tuple(combinations(range(n), k))

    def clique_mask(vertices):
        return sum(1 << edge_id[edge] for edge in combinations(vertices, 2))

    by_clique = {vertices: clique_mask(vertices) for vertices in cliques}
    positive = frozenset(by_clique.values())
    negative = frozenset(
        sum(1 << i for i, (a, b) in enumerate(edges) if coloring[a] != coloring[b])
        for coloring in product(range(k - 1), repeat=n)
        if len(set(coloring)) > 1
    )
    assert len(positive) == 4 and len(negative) == 7
    assert all(not below(u, v) for u in positive for v in negative)

    anchor = (0, 1)
    anchor_bit = 1 << edge_id[anchor]
    cleanup = frozenset({by_clique[(0, 1, 2)]})
    rectangles = {
        "anchor": (
            frozenset(u for u in positive if u & anchor_bit),
            frozenset(v for v in negative if not v & anchor_bit),
        ),
        "cleanup": (cleanup, negative),
    }

    circuit = Circuit(len(edges))
    anchor_leaf = circuit.add("oracle", "anchor")
    cleanup_leaf = circuit.add("oracle", "cleanup")
    terms = [cleanup_leaf]
    terms.append(circuit.combine("and", (anchor_leaf, edge_id[(0, 3)], edge_id[(1, 3)])))
    for vertices in ((0, 2, 3), (1, 2, 3)):
        terms.append(circuit.combine("and", (edge_id[e] for e in combinations(vertices, 2))))
    root = circuit.combine("or", terms)

    checked_interpretations = 0
    for mask, desired in [(u, 1) for u in positive] + [(v, 0) for v in negative]:
        ranges = [range(lo, hi + 1) for lo, hi in
                  (oracle_bounds(mask, rectangle) for rectangle in rectangles.values())]
        for choices in product(*ranges):
            oracle_values = dict(zip(rectangles, choices))
            assert circuit.values(mask, oracle_values)[root] == desired
            checked_interpretations += 1

    positive_values = {
        u: circuit.values(u, {name: oracle_bounds(u, rectangle)[0]
                              for name, rectangle in rectangles.items()})
        for u in positive
    }
    negative_values = {
        v: circuit.values(v, {name: oracle_bounds(v, rectangle)[1]
                              for name, rectangle in rectangles.items()})
        for v in negative
    }
    labels = {
        a: (frozenset(u for u in positive if positive_values[u][a]),
            frozenset(v for v in negative if not negative_values[v][a]))
        for a in range(len(circuit.nodes))
    }
    check_certificate(circuit, root, positive, negative, rectangles, labels)
    bad_labels = dict(labels)
    bad_labels[anchor_leaf] = (positive, labels[anchor_leaf][1])
    try:
        check_certificate(circuit, root, positive, negative, rectangles, bad_labels)
    except AssertionError:
        pass
    else:
        raise AssertionError("Invalid oracle guarantee was accepted")

    # Substitute an actual edge and the explicit cleanup clique certificate.
    for mask in range(1 << len(edges)):
        replacements = {
            "anchor": int(bool(mask & anchor_bit)),
            "cleanup": int(any(below(u, mask) for u in cleanup)),
        }
        actual = circuit.values(mask, replacements)[root]
        expected = int(any(below(u, mask) for u in positive))
        assert actual == expected

    # The remaining oracle family is empty: both substitutions are monotone.
    for rectangle, replacement in (
        (rectangles["anchor"], lambda x: int(bool(x & anchor_bit))),
        (rectangles["cleanup"], lambda x: int(any(below(u, x) for u in cleanup))),
    ):
        assert all(replacement(u) == 1 for u in rectangle[0])
        assert all(replacement(v) == 0 for v in rectangle[1])
        for mask in range(1 << len(edges)):
            for i in range(len(edges)):
                assert replacement(mask) <= replacement(mask | (1 << i))

    # A redundant off-path negative leaf distinguishes the two error notions.
    wrapper = Circuit(len(edges))
    clique_terms = [wrapper.combine("and", (edge_id[e] for e in combinations(b, 2)))
                    for b in cliques]
    monotone_root = wrapper.combine("or", clique_terms)
    negated_leaf = wrapper.add("not", edge_id[anchor])
    redundant = wrapper.add("and", monotone_root, negated_leaf)
    wrapper_root = wrapper.add("or", monotone_root, redundant)
    path_errors = 0
    feasible_errors = 0
    for u in positive:
        for v in negative:
            terminal = deterministic_leaf(wrapper, wrapper_root, u, v)
            path_errors += int(wrapper.nodes[terminal].kind == "not")
            feasible_errors += int(not (u & anchor_bit) and bool(v & anchor_bit))
    pairs = len(positive) * len(negative)
    assert path_errors == 0
    assert Fraction(feasible_errors, pairs) == Fraction(2, 7)
    for mask in range(1 << len(edges)):
        values = wrapper.values(mask, {})
        assert values[wrapper_root] == values[monotone_root]

    print(f"hard sets: {len(positive)} positive cliques, {len(negative)} negative graphs")
    print(f"robust hard-input oracle assignments checked: {checked_interpretations}")
    print(f"rectangle certificate nodes checked: {len(circuit.nodes)}")
    print("invalid oracle-leaf certificate: rejected")
    print(f"hybrid substitutions checked on all {1 << len(edges)} graph inputs")
    print("remaining oracles: 0; remaining oracle locality: 0")
    print(f"path defect: {Fraction(path_errors, pairs)}")
    print(f"natural feasible-leaf error: {Fraction(feasible_errors, pairs)}")
    print("PASS: finite hybrid-CLO contract checks (not an unrestricted lower-bound proof)")


if __name__ == "__main__":
    main()
