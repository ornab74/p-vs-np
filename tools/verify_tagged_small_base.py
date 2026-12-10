#!/usr/bin/env python3
"""Uniform tagged hard slices with a small base and preserved exact hardness.

The small domains are explicit reference checks. Large cases construct the
five-node outer DAG and check parameter arithmetic, not exponential domains.
"""

from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations, product
from math import comb

from verify_oracle_fixing import (
    approximate_by_constants, error_sets, fix_oracles, forced_closures,
    is_antichain,
)
from verify_robust_clo import (
    Circuit, Node, Rectangle, all_subsets, audit, below, dnf_circuit,
    monotone_tables,
)


def tag_code(value, length):
    if type(length) is not int or length < 1:
        raise ValueError("Tag length must be a positive integer")
    if type(value) is not int or not 0 <= value < (1 << length):
        raise ValueError("Tag value is outside its range")
    return sum(1 << (2 * i + ((value >> i) & 1)) for i in range(length))


def outer_circuit(payload_width, tag_bits):
    if type(payload_width) is not int or payload_width < 1:
        raise ValueError("Payload width must be a positive integer")
    if type(tag_bits) is not int or tag_bits < 1:
        raise ValueError("Tag length must be a positive integer")
    easy_bit = payload_width + 2 * tag_bits
    nodes = (
        Node("input", (easy_bit,)), Node("input", (easy_bit + 1,)),
        Node("oracle", (0,)), Node("and", (1, 2)), Node("or", (0, 3)),
    )
    return Circuit(easy_bit + 2, 1, nodes, 4)


@dataclass(frozen=True)
class TaggedInstance:
    payload_width: int
    tag_bits: int
    positive: frozenset
    negative: frozenset
    rectangle: Rectangle
    circuit: Circuit


def encode(payload, tag, payload_width, tag_bits, positive):
    easy_bit = payload_width + 2 * tag_bits
    return (
        payload | (tag_code(tag, tag_bits) << payload_width)
        | (int(positive and tag != 0) << easy_bit)
        | (int(tag == 0) << (easy_bit + 1))
    )


def build_instance(payload_width, positive, negative, tag_bits):
    circuit = outer_circuit(payload_width, tag_bits)
    positive, negative = frozenset(positive), frozenset(negative)
    if not positive or not negative:
        raise ValueError("Both original hard sides must be nonempty")
    if any(type(x) is not int or not 0 <= x < (1 << payload_width)
           for x in positive | negative):
        raise ValueError("Payload is outside the declared cube")
    if not is_antichain(positive) or not is_antichain(negative):
        raise ValueError("Original hard sides must be separate antichains")
    if any(below(u, v) for u in positive for v in negative):
        raise ValueError("Original hard pair is not monotonically separable")
    lifted_u = frozenset(encode(u, z, payload_width, tag_bits, True)
                         for u in positive for z in range(1 << tag_bits))
    lifted_v = frozenset(encode(v, z, payload_width, tag_bits, False)
                         for v in negative for z in range(1 << tag_bits))
    hard_u = frozenset(encode(u, 0, payload_width, tag_bits, True) for u in positive)
    hard_v = frozenset(encode(v, 0, payload_width, tag_bits, False) for v in negative)
    return TaggedInstance(payload_width, tag_bits, lifted_u, lifted_v,
                          Rectangle(hard_u, hard_v), circuit)


def lift_separator(circuit, tag_bits):
    if circuit.oracle_count:
        raise ValueError("Lift an ordinary monotone separator")
    if type(tag_bits) is not int or tag_bits < 1:
        raise ValueError("Tag length must be a positive integer")
    easy_bit = circuit.width + 2 * tag_bits
    nodes = list(circuit.nodes)
    easy, hard = len(nodes), len(nodes) + 1
    nodes += [Node("input", (easy_bit,)), Node("input", (easy_bit + 1,))]
    nodes.append(Node("and", (hard, circuit.root)))
    nodes.append(Node("or", (easy, len(nodes) - 1)))
    return Circuit(easy_bit + 2, 0, tuple(nodes), len(nodes) - 1)


def restrict_hard_slice(circuit, payload_width, tag_bits):
    if circuit.oracle_count or circuit.width != payload_width + 2 * tag_bits + 2:
        raise ValueError("Restriction needs a matching ordinary tagged circuit")
    fixed = encode(0, 0, payload_width, tag_bits, False)
    nodes = tuple(
        Node("constant", ((fixed >> node.args[0]) & 1,))
        if node.kind == "input" and node.args[0] >= payload_width else node
        for node in circuit.nodes
    )
    return Circuit(payload_width, 0, nodes, circuit.root)


def term_separator(width, positive):
    nodes = [Node("input", (i,)) for i in range(width)]
    terms = []
    for point in sorted(positive):
        bits = [i for i in range(width) if point & (1 << i)]
        if not bits:
            nodes.append(Node("constant", (1,)))
            root = len(nodes) - 1
        else:
            root = bits[0]
            for bit in bits[1:]:
                nodes.append(Node("and", (root, bit)))
                root = len(nodes) - 1
        terms.append(root)
    root = terms[0]
    for term in terms[1:]:
        nodes.append(Node("or", (root, term)))
        root = len(nodes) - 1
    return Circuit(width, 0, tuple(nodes), root)


def verify_instance(width, positive, negative, tag_bits, *, full_payload):
    instance = build_instance(width, positive, negative, tag_bits)
    u, v = instance.positive, instance.negative
    rectangle, clo = instance.rectangle, instance.circuit
    epsilon = Fraction(1, 1 << tag_bits)
    assert len(clo.nodes) == 5 and clo.width == width + 2 * tag_bits + 2
    assert len(u) == len(positive) * (1 << tag_bits)
    assert len(v) == len(negative) * (1 << tag_bits)
    assert is_antichain(u) and is_antichain(v)
    assert audit(clo, u, v, (rectangle,)).robust
    assert forced_closures(u, v, (rectangle,)) == (rectangle,)
    p, q = {x: Fraction(1, len(u)) for x in u}, {x: Fraction(1, len(v)) for x in v}
    result = approximate_by_constants(clo, p, q, (rectangle,))
    assert result.original_locality == epsilon**2
    assert result.cover.cost == result.total_error == epsilon
    for constant in (0, 1):
        fn, fp = error_sets(fix_oracles(clo, (constant,)), u, v)
        assert fn == (rectangle.positive if constant == 0 else frozenset())
        assert fp == (rectangle.negative if constant == 1 else frozenset())
    base = Circuit(clo.width, 0, (Node("input", (width + 2 * tag_bits,)),), 0)
    assert error_sets(base, u, v) == (rectangle.positive, frozenset())

    original = term_separator(width, positive)
    assert audit(original, frozenset(positive), frozenset(negative), ()).robust
    lifted = lift_separator(original, tag_bits)
    assert len(lifted.nodes) == len(original.nodes) + 4
    assert audit(lifted, u, v, ()).robust
    restricted = restrict_hard_slice(lifted, width, tag_bits)
    assert len(restricted.nodes) == len(lifted.nodes)
    assert audit(restricted, frozenset(positive), frozenset(negative), ()).robust
    points = range(1 << width) if full_payload else sorted(set(positive) | set(negative))
    checks = 0
    for point in points:
        expected = original.values(point, ())[original.root]
        projected = encode(point, 0, width, tag_bits, False)
        assert restricted.values(point, ())[restricted.root] == expected
        assert lifted.values(projected, ())[lifted.root] == expected
        checks += 1
    return len(u) + len(v), checks


def verify_generic_pairs():
    antichains = [side for side in all_subsets(frozenset(range(4))) if side and is_antichain(side)]
    cases = hard_points = payload_checks = 0
    for positive, negative in product(antichains, repeat=2):
        if any(below(u, v) for u in positive for v in negative):
            continue
        for tag_bits in (1, 2, 3):
            hard, checks = verify_instance(2, positive, negative, tag_bits, full_payload=True)
            cases += 1
            hard_points += hard
            payload_checks += checks
    # The restriction identity is independent of the chosen hard pair.
    function_checks = 0
    for table in monotone_tables(3):
        original = dnf_circuit(3, 0, table)
        for tag_bits in (1, 2):
            lifted = lift_separator(original, tag_bits)
            restricted = restrict_hard_slice(lifted, 3, tag_bits)
            for point in range(8):
                expected = (table >> point) & 1
                assert restricted.values(point, ())[restricted.root] == expected
                function_checks += 1
    return cases, hard_points, payload_checks, function_checks


def verify_graph_pairs():
    cases = ((4, 3, 1), (4, 3, 3), (5, 3, 2), (5, 4, 1), (6, 4, 1), (6, 5, 2))
    hard_points = payload_checks = 0
    for n, k, tag_bits in cases:
        edges = tuple(combinations(range(n), 2))
        positive = frozenset(sum(1 << i for i, (a, b) in enumerate(edges) if a in chosen and b in chosen)
                             for chosen in map(frozenset, combinations(range(n), k)))
        negative = frozenset(sum(1 << i for i, (a, b) in enumerate(edges) if colors[a] != colors[b])
                             for colors in product(range(k - 1), repeat=n)
                             if len(set(colors)) == k - 1)
        hard, checks = verify_instance(len(edges), positive, negative, tag_bits, full_payload=n <= 5)
        hard_points += hard
        payload_checks += checks
        print(f"tagged CLIQUE n={n} k={k} t={tag_bits}: base nodes=1, CLO nodes=5, "
              f"error={Fraction(1, 1 << tag_bits)}, locality={Fraction(1, 1 << (2 * tag_bits))}")
    return len(cases), hard_points, payload_checks


def verify_large_parameters():
    for r in (5, 6, 8):
        n, k = (2 * r)**4, r
        payload = comb(n, 2)
        tag_bits = payload
        clo = outer_circuit(payload, tag_bits)
        assert 5 <= k and k**4 <= n
        assert len(clo.nodes) == 5 and clo.width == 3 * payload + 2
        assert 3 * tag_bits == clo.width - 2
        assert 3 * (2 * tag_bits) == 2 * (clo.width - 2)
        # The final two equalities check the negative base-two exponents of
        # epsilon and mu without materializing exponentially tiny fractions.
    return 3


def verify_invalid():
    requests = (
        lambda: build_instance(0, {0}, {1}, 1),
        lambda: build_instance(2, {1}, {2}, 0),
        lambda: build_instance(2, set(), {2}, 1),
        lambda: build_instance(2, {1}, {4}, 1),
        lambda: build_instance(2, {1, 3}, {2}, 1),
        lambda: build_instance(2, {1}, {3}, 1),
        lambda: tag_code(2, 1),
    )
    for request in requests:
        try:
            request()
        except ValueError:
            pass
        else:
            raise AssertionError("Invalid tagged specification was accepted")
    return len(requests)


def main():
    generic = verify_generic_pairs()
    graphs = verify_graph_pairs()
    large, invalid = verify_large_parameters(), verify_invalid()
    print(f"generic tagged hard pairs={generic[0]}; hard points checked={generic[1]}; "
          f"all-payload checks={generic[2]}; all three-bit monotone-function restriction checks={generic[3]}")
    print(f"source CLIQUE cases={graphs[0]}; hard points checked={graphs[1]}; payload projection checks={graphs[2]}")
    print(f"large five-node constructions and exponent checks={large}; invalid inputs rejected={invalid}")
    print("PASS: generic small-base cleanup barrier on tagged domains; original CLIQUE distribution is a separate question")


if __name__ == "__main__":
    main()
