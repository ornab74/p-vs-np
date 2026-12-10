#!/usr/bin/env python3
"""Finite combinatorial checks of the frozen-invariant CLIQUE projection."""
from collections import Counter
from itertools import combinations, product
import random


def edge(u, v):
    return (u, v) if u < v else (v, u)


def position_graph(n, k, E):
    return {(p*n+i, q*n+j) for p in range(k) for q in range(p+1, k)
            for i in range(n) for j in range(n) if i != j and edge(i, j) in E}


def clique_number(n, E):
    adj = [set() for _ in range(n)]
    for u, v in E:
        adj[u].add(v)
        adj[v].add(u)
    best = 0

    def visit(candidates, size):
        nonlocal best
        best = max(best, size)
        while candidates and size + len(candidates) > best:
            v = candidates.pop()
            visit(candidates & adj[v], size+1)
    visit(set(range(n)), 0)
    return best


def gadget(k):
    assert k >= 11
    blocks = [list(range(5*i, 5*i+5)) for i in range(5)]
    if k > 11:
        blocks.append(list(range(25, k+14)))
    E = {edge(B[i], B[(i+1)%5]) for B in blocks[:5] for i in range(5)}
    if k > 11:
        E.update(combinations(blocks[-1], 2))
    E.update(edge(u, v) for A, B in combinations(blocks, 2) for u in A for v in B)
    return E, blocks


def project(n, k, r, E):
    F = position_graph(n, k, E)
    J, blocks = gadget(k)
    starts = [n*k+i*(k+14) for i in range(r+1)]
    for a in starts:
        F.update((a+u, a+v) for u, v in J)
    anchor = n*k+(r+1)*(k+14)
    F.update((u, anchor) for u in range(anchor))
    return F, starts, anchor


def main():
    counts = Counter()
    # Exhaust every small input graph; independently solve the position graph.
    for n in range(2, 6):
        coords = list(combinations(range(n), 2))
        for mask in range(1 << len(coords)):
            E = {e for i, e in enumerate(coords) if mask >> i & 1}
            w = clique_number(n, E)
            for k in range(2, n+1):
                F = position_graph(n, k, E)
                assert clique_number(n*k, F) == min(k, w)
                assert all(u//n != v//n for u, v in F)
                assert all(((i, n+j) in F) == (edge(i, j) in E)
                           for i, j in coords)
                counts['position_projection_cases'] += 1
    for k in range(11, 18):
        J, blocks = gadget(k)
        assert clique_number(k+14, J) == k-1
        for B in blocks[:5]:
            internal = {e for e in J if set(e) <= set(B)}
            assert len(internal) == 5
            assert not any(all(edge(u, v) in internal for u, v in combinations(T, 2))
                           for T in combinations(B, 3))
            assert not any(all(c[B.index(u)] != c[B.index(v)] for u, v in internal)
                           for c in product(range(2), repeat=5))
            c = [0, 1, 0, 1, 2]
            assert all(c[B.index(u)] != c[B.index(v)] for u, v in internal)
        assert all(edge(u, v) in J for A, B in combinations(blocks, 2) for u in A for v in B)
        counts['gadget_cases'] += 1
    rng = random.Random(20261210)
    for k in (11, 12, 14):
        n = k+1
        coords = list(combinations(range(n), 2))
        for E in (set(), set(coords), set(combinations(range(k-1), 2)),
                  set(combinations(range(k), 2)), {e for e in coords if rng.randrange(2)}):
            w = clique_number(n, E)
            for r in (0, 1, 3):
                F, starts, anchor = project(n, k, r, E)
                B = {e for e in F if e[1] < n*k}
                assert B == position_graph(n, k, E)
                assert all(u//n != v//n and u % n != v % n and edge(u % n, v % n) in E
                           for u, v in B)
                t = min(k, w)
                W = next(T for T in combinations(range(n), t)
                         if all(e in E for e in combinations(T, 2)))
                lifted = [i*n+v for i, v in enumerate(W)]
                assert all(e in B for e in combinations(lifted, 2))
                assert all((i, anchor) in F for i in range(anchor))
                J, _ = gadget(k)
                for a in starts:
                    assert {e for e in F if a <= e[0] < e[1] < a+k+14} == {
                        (a+u, a+v) for u, v in J}
                assert all(v == anchor or (u < n*k and v < n*k) or
                           any(a <= u < v < a+k+14 for a in starts) for u, v in F)
                assert 1+max(min(k, w), k-1) == k+int(w >= k)
                for _ in range(30):
                    S = set(rng.sample(range(anchor+1), rng.randint(0, r)))
                    assert any(not (S & set(range(a, a+k+14))) for a in starts)
                    counts['deletion_cases'] += 1
                for e in rng.sample(coords, 4):
                    F2, _, _ = project(n, k, r, E | {e})
                    assert F <= F2
                    assert ((e[0], n+e[1]) in F) == (e in E)
                    counts['order_embedding_checks'] += 1
                counts['full_projection_cases'] += 1
    for name, value in sorted(counts.items()):
        print(f'{name}: {value}')
    print('PASS: finite combinatorial checks; no SDP solver or asymptotic proof claim.')


if __name__ == '__main__':
    main()
