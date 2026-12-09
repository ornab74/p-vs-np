"""Finite checks of exact masked, hashed decision-to-witness self-reduction.

The oracle enumerates witnesses; it is deliberately exponential. Local formulas
are finite truth tables, not a polynomial-time SAT solver. The mathematical
theorem and its scope are in FORMAL_LAYERED_LANGUAGE.md.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from itertools import combinations, product
from typing import Callable, Iterable

Bits = tuple[int, ...]
Witness = tuple[tuple[int, ...], tuple[Bits, ...]]
BIT_SETS = (frozenset(), frozenset({0}), frozenset({1}), frozenset({0, 1}))


@dataclass(frozen=True)
class Instance:
    layers: tuple[tuple[int, ...], ...]
    masks: tuple[frozenset[int], ...]
    edges: frozenset[tuple[int, int]]
    allowed_assignments: tuple[frozenset[Bits], ...]  # one truth table per vertex
    assignment_masks: tuple[tuple[frozenset[int], ...], ...]  # per vertex, per bit
    assignment_width: int
    hash_rows: tuple[int, ...] = ()  # affine rows on sparse witness encoding
    hash_offset: int = 0


def edge_key(u: int, v: int) -> tuple[int, int]:
    return (u, v) if u < v else (v, u)


def valid_vertex_tuple(instance: Instance, vertices: tuple[int, ...]) -> bool:
    return (
        len(vertices) == len(instance.layers)
        and len(set(vertices)) == len(vertices)
        and all(v in instance.layers[r] and v in instance.masks[r]
                for r, v in enumerate(vertices))
        and all(edge_key(u, v) in instance.edges for u, v in combinations(vertices, 2))
    )


def sparse_encoding(instance: Instance, witness: Witness) -> int:
    vertices, assignments = witness
    encoded = 0
    for v, bits in zip(vertices, assignments):
        start = v * (instance.assignment_width + 1)
        encoded |= 1 << start
        for j, bit in enumerate(bits):
            encoded |= bit << (start + j + 1)
    return encoded


def hash_value(instance: Instance, witness: Witness) -> int:
    encoded = sparse_encoding(instance, witness)
    value = instance.hash_offset
    for j, row in enumerate(instance.hash_rows):
        value ^= ((row & encoded).bit_count() & 1) << j
    return value


def verify_witness(instance: Instance, witness: Witness) -> bool:
    vertices, assignments = witness
    if not valid_vertex_tuple(instance, vertices) or len(assignments) != len(vertices):
        return False
    for v, bits in zip(vertices, assignments):
        if len(bits) != instance.assignment_width or bits not in instance.allowed_assignments[v]:
            return False
        if any(bit not in instance.assignment_masks[v][j] for j, bit in enumerate(bits)):
            return False
    return hash_value(instance, witness) == 0


def iter_witnesses(instance: Instance) -> Iterable[Witness]:
    candidates = [tuple(v for v in layer if v in instance.masks[r])
                  for r, layer in enumerate(instance.layers)]
    for vertices in product(*candidates):
        if not valid_vertex_tuple(instance, vertices):
            continue
        per_vertex = [tuple(bits for bits in sorted(instance.allowed_assignments[v])
                            if all(bit in instance.assignment_masks[v][j]
                                   for j, bit in enumerate(bits))) for v in vertices]
        for assignments in product(*per_vertex):
            witness = (vertices, assignments)
            if hash_value(instance, witness) == 0:
                yield witness


def witnesses(instance: Instance) -> list[Witness]:
    return list(iter_witnesses(instance))


def decide(instance: Instance) -> bool:
    return next(iter_witnesses(instance), None) is not None


def pin_vertices(instance: Instance, prefix: tuple[int, ...]) -> Instance:
    if len(prefix) > len(instance.layers):
        raise ValueError("prefix has too many positions")
    masks = list(instance.masks)
    for r, vertex in enumerate(prefix):
        if vertex not in instance.layers[r]:
            raise ValueError("vertex is not in the specified layer")
        masks[r] = masks[r] & frozenset({vertex})
    return replace(instance, masks=tuple(masks))


def pin_assignment_bit(instance: Instance, layer: int, bit_index: int, value: int) -> Instance:
    if value not in (0, 1) or not 0 <= bit_index < instance.assignment_width:
        raise ValueError("invalid assignment-bit restriction")
    if len(instance.masks[layer]) != 1:
        raise ValueError("assignment pinning requires a singleton vertex mask")
    vertex = next(iter(instance.masks[layer]))
    all_masks = [list(vertex_masks) for vertex_masks in instance.assignment_masks]
    all_masks[vertex][bit_index] = all_masks[vertex][bit_index] & frozenset({value})
    return replace(instance, assignment_masks=tuple(tuple(x) for x in all_masks))


def encode_fixed_width(instance: Instance) -> tuple[int, ...]:
    """Encode this finite model for fixed layers, assignment width and hash width.

    Formula truth tables use 2**d bits here; this is solely a finite verifier.
    The general theorem instead reserves a polynomial-width formula encoding.
    Empty masks occupy the same slots as nonempty masks.
    """
    vertex_count = len(instance.allowed_assignments)
    bits = [int(edge in instance.edges) for edge in combinations(range(vertex_count), 2)]
    for allowed in instance.allowed_assignments:
        bits.extend(int(assignment in allowed)
                    for assignment in product((0, 1), repeat=instance.assignment_width))
    bits.extend(int(v in instance.masks[r]) for r, layer in enumerate(instance.layers) for v in layer)
    bits.extend(int(value in mask) for vertex_masks in instance.assignment_masks
                for mask in vertex_masks for value in (0, 1))
    witness_width = vertex_count * (instance.assignment_width + 1)
    bits.extend((row >> j) & 1 for row in instance.hash_rows for j in range(witness_width))
    bits.extend((instance.hash_offset >> j) & 1 for j in range(len(instance.hash_rows)))
    return tuple(bits)


def extract_witness(instance: Instance, oracle: Callable[[Instance], bool] = decide) -> Witness | None:
    """Total extractor: NO or a witness, with at most 1+B+t*d oracle calls."""
    if not oracle(instance):
        return None
    current = instance
    chosen: list[int] = []
    for r in range(len(instance.layers)):
        for vertex in sorted(current.masks[r]):
            candidate = pin_vertices(current, tuple(chosen + [vertex]))
            if oracle(candidate):
                current = candidate
                chosen.append(vertex)
                break
        else:
            raise AssertionError("a correct oracle must preserve a witness in the vertex phase")
    assignments = []
    for r in range(len(instance.layers)):
        bits = []
        for j in range(instance.assignment_width):
            zero = pin_assignment_bit(current, r, j, 0)
            value = 0 if oracle(zero) else 1
            current = zero if value == 0 else pin_assignment_bit(current, r, j, 1)
            bits.append(value)
        assignments.append(tuple(bits))
    result = (tuple(chosen), tuple(assignments))
    if not verify_witness(instance, result):
        raise AssertionError("extracted witness does not satisfy the original instance")
    return result


def check_instance(instance: Instance) -> tuple[int, int, int]:
    """Check exact witness sets, complete extraction, length and query count."""
    original = set(witnesses(instance))
    original_width = len(encode_fixed_width(instance))
    vertex_checks = 0
    bit_checks = 0
    for length in range(len(instance.layers) + 1):
        for prefix in product(*instance.layers[:length]):
            pinned = pin_vertices(instance, prefix)
            expected = {w for w in original if w[0][:length] == prefix}
            assert set(witnesses(pinned)) == expected, ("vertex equivalence", instance, prefix)
            assert len(encode_fixed_width(pinned)) == original_width
            vertex_checks += 1
    for vertices in product(*instance.layers):
        pinned = pin_vertices(instance, vertices)
        if any(len(mask) != 1 for mask in pinned.masks):
            continue
        base = {w for w in original if w[0] == vertices}
        for layer in range(len(instance.layers)):
            for j in range(instance.assignment_width):
                for value in (0, 1):
                    restricted = pin_assignment_bit(pinned, layer, j, value)
                    expected = {w for w in base if w[1][layer][j] == value}
                    assert set(witnesses(restricted)) == expected, ("bit equivalence", instance)
                    assert len(encode_fixed_width(restricted)) == original_width
                    bit_checks += 1
    query_count = 0

    def checked_oracle(query: Instance) -> bool:
        nonlocal query_count
        query_count += 1
        assert len(encode_fixed_width(query)) == original_width
        assert query.layers == instance.layers and query.edges == instance.edges
        assert query.allowed_assignments == instance.allowed_assignments
        assert query.hash_rows == instance.hash_rows and query.hash_offset == instance.hash_offset
        assert all(new <= old for new, old in zip(query.masks, instance.masks))
        assert all(new <= old for new_vertex, old_vertex in
                   zip(query.assignment_masks, instance.assignment_masks)
                   for new, old in zip(new_vertex, old_vertex))
        return decide(query)

    result = extract_witness(instance, checked_oracle)
    assert (result is not None) == bool(original)
    if result is not None:
        assert result in original and verify_witness(instance, result)
    bound = 1 + len(instance.allowed_assignments) + len(instance.layers) * instance.assignment_width
    assert query_count <= bound, (query_count, bound)
    return vertex_checks, bit_checks, int(result is not None)


def all_masks(layers: tuple[tuple[int, ...], ...]) -> Iterable[tuple[frozenset[int], ...]]:
    vertex_count = sum(map(len, layers))
    for mask in range(1 << vertex_count):
        yield tuple(frozenset(v for v in layer if mask & (1 << v)) for layer in layers)


def singleton_layer_cases() -> Iterable[Instance]:
    """65,536: all graphs, local truth tables, masks and one-bit affine seeds."""
    layers = ((0,), (1,))
    for edge_on, formulas, masks, assignment_sets, row, offset in product(
        (False, True), product(BIT_SETS, repeat=2), tuple(all_masks(layers)),
        product(BIT_SETS, repeat=2), range(16), (0, 1),
    ):
        yield Instance(
            layers, masks, frozenset({(0, 1)}) if edge_on else frozenset(),
            tuple(frozenset((bit,) for bit in allowed) for allowed in formulas),
            tuple((allowed,) for allowed in assignment_sets), 1, (row,), offset,
        )


def vertex_choice_cases() -> Iterable[Instance]:
    """32,768: 2x1 layers; all edges, vertex masks, TOP/BOT blocks and seeds."""
    layers = ((0, 1), (2,))
    for edge_mask, masks, formula_mask, row, offset in product(
        range(4), tuple(all_masks(layers)), range(8), range(64), (0, 1),
    ):
        yield Instance(
            layers, masks,
            frozenset(edge for j, edge in enumerate(((0, 2), (1, 2))) if edge_mask & (1 << j)),
            tuple(frozenset({(0,), (1,)}) if formula_mask & (1 << v) else frozenset()
                  for v in range(3)),
            tuple((frozenset({0, 1}),) for _ in range(3)), 1, (row,), offset,
        )


def regressions() -> int:
    # Replacing the existing {1} mask by {0} used to create a forbidden witness.
    restricted = Instance(((0,),), (frozenset({0}),), frozenset(),
                          (frozenset({(0,), (1,)}),), ((frozenset({1}),),), 1)
    assert decide(restricted) and not decide(pin_assignment_bit(restricted, 0, 0, 0))
    assert extract_witness(restricted) == ((0,), ((1,),))

    # A forbidden vertex must stay forbidden even when it satisfies its formula.
    forbidden = Instance(((0, 1),), (frozenset({1}),), frozenset(),
                         (frozenset({(0,)}), frozenset({(1,)})),
                         ((frozenset({0, 1}),), (frozenset({0, 1}),)), 1)
    assert not decide(pin_vertices(forbidden, (0,)))
    assert extract_witness(forbidden) == ((1,), ((1,),))

    # The two bits are coupled by a fixed affine hash: alpha_0 XOR alpha_1 = 1.
    coupled = Instance(((0,), (1,)), (frozenset({0}), frozenset({1})),
                       frozenset({(0, 1)}), (frozenset({(0,), (1,)}),) * 2,
                       ((frozenset({0, 1}),),) * 2, 1, ((1 << 1) | (1 << 3),), 1)
    assert set(witnesses(coupled)) == {((0, 1), ((0,), (1,))), ((0, 1), ((1,), (0,)))}

    # Positive hash width includes the zero-affine slice, with identical witnesses.
    zero_hash = replace(coupled, hash_rows=(0,), hash_offset=0)
    assert witnesses(zero_hash) == witnesses(replace(zero_hash, hash_rows=()))

    # A nonzero, full-row-rank hash reads a forced sentinel assignment bit.
    sentinel = replace(coupled, assignment_masks=((frozenset({0, 1}),), (frozenset({0}),)),
                       hash_rows=(1 << 3,), hash_offset=0)
    assert witnesses(sentinel) == witnesses(replace(sentinel, hash_rows=()))
    assert hash_value(sentinel, ((0, 1), ((0,), (1,)))) == 1
    assert not decide(replace(sentinel, edges=frozenset()))

    # Boundary cases: no assignment bits, an empty layer, and a two-bit hash.
    no_bits = Instance(((0,),), (frozenset({0}),), frozenset(),
                       (frozenset({()}),), ((),), 0, (1,), 1)
    empty_layer = Instance(((), (0,)), (frozenset(), frozenset({0})), frozenset(),
                           (frozenset({(0,)}),), ((frozenset({0}),),), 1)
    two_bit_hash = replace(coupled, hash_rows=(1 << 1, 1 << 3), hash_offset=2)
    cases = (restricted, forbidden, coupled, zero_hash, sentinel,
             replace(sentinel, edges=frozenset()), no_bits, empty_layer, two_bit_hash)
    for instance in cases:
        check_instance(instance)
    return len(cases)


if __name__ == "__main__":
    regression_count = regressions()
    totals = [0, 0, 0]
    case_count = 0
    for name, cases in (("two singleton layers (all one-bit local truth tables)", singleton_layer_cases()),
                        ("2x1 layers (all TOP/BOT local tables)", vertex_choice_cases())):
        count = 0
        for instance in cases:
            result = check_instance(instance)
            totals = [a + b for a, b in zip(totals, result)]
            count += 1
        case_count += count
        print(f"{name}: {count:,} exhaustive instances PASS")
    print(f"mask/hash/boundary regressions: {regression_count} PASS")
    print(f"exact vertex-pinning checks: {totals[0]:,} PASS")
    print(f"exact assignment-pinning checks: {totals[1]:,} PASS")
    print(f"total extraction checks: {case_count:,} PASS ({totals[2]:,} YES, {case_count-totals[2]:,} NO)")
    print("same-length query serialization, unchanged hash, original-mask preservation, query bounds: PASS")
    print("Scope: finite implementation checks; the decision oracle uses exhaustive search.")
