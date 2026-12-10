#!/usr/bin/env python3
"""Finite checks for the fixed-label maximal gap family and audit coupling."""
from itertools import combinations, product
from collections import Counter
import random


def edge(a, b):
    return tuple(sorted((a, b)))


def seed_rows(m):
    d = m - 3
    assert d >= 1
    rows = [(0,) * d, (1,) * d]
    for j in range((d - 1).bit_length()):
        r = tuple((i >> j) & 1 for i in range(d))
        rows.extend((r, tuple(1 - x for x in r)))
    return [p + r for p in ((0, 0, 0), (0, 1, 1), (1, 0, 1), (1, 1, 0))
            for r in rows]


def template(m, extra, k):
    assert m >= 4 and k >= 13 and extra >= 0
    seeds = seed_rows(m)
    b = len(seeds) + extra
    L = 2 * m + b
    n = L + k + 12
    blocks = [list(range(L))]
    blocks += [list(range(L + 5*i, L + 5*(i+1))) for i in range(5)]
    if k > 13:
        blocks.append(list(range(L + 25, n)))
    fixed = {edge(2*i, 2*i+1) for i in range(m)}
    free = []
    for j in range(b):
        v = 2*m + j
        for i in range(m):
            if j < len(seeds) or i < 3:
                bit = seeds[j][i] if j < len(seeds) else 0
                fixed.add(edge(v, 2*i+bit))
            else:
                free.append((edge(v, 2*i), edge(v, 2*i+1)))
    for block in blocks[1:6]:
        fixed.update(edge(block[i], block[(i+1) % 5]) for i in range(5))
    if k > 13:
        fixed.update(combinations(blocks[-1], 2))
    for A, B in combinations(blocks, 2):
        fixed.update(edge(a, b) for a in A for b in B)
    all_edges = set(combinations(range(n), 2))
    forbidden = all_edges - fixed - {e for pair in free for e in pair}
    return n, blocks, fixed, free, forbidden


def build(fixed, free, bits):
    return fixed | {p[bit] for p, bit in zip(free, bits)}


def guard(E, free, forbidden):
    return bool(E & forbidden) or any(a in E and b in E for a, b in free)


def check_graph(n, blocks, E, k, counts):
    L = len(blocks[0])
    adj = [set() for _ in range(n)]
    for a, b in E:
        adj[a].add(b)
        adj[b].add(a)
    # Verify the clique and coloring numbers of the variable block independently.
    A = set(range(L))
    assert any(a in A and b in A for a, b in E)
    for a, b in E:
        if a in A and b in A:
            assert not (adj[a] & adj[b] & A)
    colors = {}
    for start in A:
        if start in colors:
            continue
        colors[start] = 0
        stack = [start]
        while stack:
            a = stack.pop()
            for b in adj[a] & A:
                if b not in colors:
                    colors[b] = 1 - colors[a]
                    stack.append(b)
    assert any(colors[a] == colors[b] for a, b in E if a in A and b in A)
    # A proper three-coloring is found by taking the matching as the first block.
    # Its endpoint count is determined by the matching edges among the first vertices.
    m = 0
    while edge(2*m, 2*m+1) in E and 2*m+1 < L:
        m += 1
    col = [i % 2 if i < 2*m else 2 for i in range(L)]
    assert all(col[a] != col[b] for a, b in E if a in A and b in A)
    witnesses = [[0, 1]] + [[B[0], B[1]] for B in blocks[1:6]]
    if len(blocks) == 7:
        witnesses.append(blocks[-1])
    assert sum(map(len, witnesses)) == k-1
    for B, W in zip(blocks, witnesses):
        assert all(edge(a, b) in E for a, b in combinations(W, 2))
        if B != blocks[0] and len(B) == 5 and B in blocks[1:6]:
            assert sum(edge(a, b) in E for a, b in combinations(B, 2)) == 5
            assert not any(all(edge(a, b) in E for a, b in combinations(T, 2))
                           for T in combinations(B, 3))
    for A, B in combinations(blocks, 2):
        assert all(edge(a, b) in E for a in A for b in B)
    owner = {a: j for j, B in enumerate(blocks) for a in B}
    for a, b in combinations(range(n), 2):
        if (a, b) in E:
            continue
        j = owner[a]
        assert owner[b] == j
        c = next(iter(adj[a] & adj[b] & set(blocks[j])))
        W = [a, b, c] + [v for i, S in enumerate(witnesses) if i != j for v in S]
        assert len(W) == k and all(edge(u, v) in E or edge(u, v) == (a, b)
                                   for u, v in combinations(W, 2))
        counts['single_edge_clique_witnesses'] += 1
    counts['maximal_gap_graphs'] += 1


def main():
    counts = Counter()
    rng = random.Random(7321)
    for m, extra, k in ((4, 2, 13), (4, 4, 17), (5, 2, 13), (6, 2, 14),
                        (8, 4, 13), (16, 5, 19)):
        n, blocks, fixed, free, forbidden = template(m, extra, k)
        t = len(free)
        assert t == (m-3)*extra
        bits_list = list(product((0, 1), repeat=t)) if t <= 6 else [
            tuple(rng.randrange(2) for _ in range(t)) for _ in range(12)]
        family = [build(fixed, free, bits) for bits in bits_list]
        assert len({frozenset(H) for H in family}) == len(family)
        for H in family:
            assert not guard(H, free, forbidden)
            check_graph(n, blocks, H, k, counts)
        if t <= 6:
            for states in product(range(4), repeat=t):
                X = fixed | {e for p, state in zip(free, states)
                             for i, e in enumerate(p) if state & (1 << i)}
                below = any(X <= H for H in family)
                assert guard(X, free, forbidden) == (not below)
                # On this cube with all fixed edges, a conflicting pair creates K_k;
                # absent a conflict the graph is contained in a family member.
                base = not below or any(H <= X for H in family)
                g = base and guard(X, free, forbidden)
                for H in family:
                    patched = g or H <= X
                    assert (patched != g) == (X == H)
                    counts['point_patch_comparisons'] += 1
                counts['downward_cube_cases'] += 1
            for H in family:
                for e in rng.sample(sorted(forbidden), min(10, len(forbidden))):
                    assert guard(H | {e}, free, forbidden)
                    counts['forbidden_edge_checks'] += 1
    # Exact coupling on a finite oracle domain with adaptive queries.
    # g accepts labels >= L0; each g_H differs only at one label H < L0.
    L0, q, seeds = 32, 7, 128
    def transcript(seed, H=None):
        local = random.Random(seed)
        result = []
        prev = 0
        for _ in range(q):
            x = (local.randrange(2*L0) + 11*prev) % (2*L0)
            prev = int(x >= L0 or x == H)
            result.append((x, prev))
        return result
    hits = Counter()
    for seed in range(seeds):
        base = transcript(seed)
        queried = {x for x, _ in base}
        for H in range(L0):
            different = transcript(seed, H) != base
            assert different == (H in queried)
            hits[H] += different
            counts['adaptive_coupling_checks'] += 1
    assert sum(hits.values()) <= q*seeds
    assert min(hits.values())*L0 <= q*seeds
    for name, value in sorted(counts.items()):
        print(f'{name}: {value}')
    print('PASS: finite checks only; asymptotic claims require the written proofs.')


if __name__ == '__main__':
    main()
