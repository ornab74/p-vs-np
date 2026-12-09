#!/usr/bin/env python3
"""Finite checks for cheap feasible-leaf versus costly exact-path consistency.

This is a reference test of arithmetic/combinatorics, not an asymptotic proof.
"""
from __future__ import annotations

from fractions import Fraction
from itertools import combinations, product
from math import ceil, comb, log2


def onto_colorings(n: int, q: int):
    return (chi for chi in product(range(q), repeat=n) if len(set(chi)) == q)


def onto_count(n: int, q: int) -> int:
    return sum((-1) ** i * comb(q, i) * (q - i) ** n for i in range(q + 1))


def negative_graph_masks(n: int, q: int):
    edges = list(combinations(range(n), 2))
    colors = list(onto_colorings(n, q))
    masks = {sum(1 << i for i, (a, b) in enumerate(edges) if chi[a] != chi[b])
             for chi in colors}
    # Every graph in the surjective distribution has q! labeled preimages.
    # Graph set uniformity is therefore the same as uniform onto colorings.
    assert len(colors) % len(masks) == 0
    return edges, masks, colors


def positive_graph_masks(n: int, k: int):
    edges = list(combinations(range(n), 2))
    return {sum(1 << i for i, (a, b) in enumerate(edges) if a in clique and b in clique)
            for clique in map(set, combinations(range(n), k))}


def check_reverse_literal_mass(n: int, k: int):
    q = k - 1
    assert 3 <= k < n
    u = positive_graph_masks(n, k)
    edges, v, colorings = negative_graph_masks(n, q)
    expected = (1 - Fraction(k * (k - 1), n * (n - 1))) * (1 - Fraction(onto_count(n - 1, q), onto_count(n, q)))
    assert len(u) == comb(n, k)
    assert len(colorings) == onto_count(n, q)
    assert len(edges) == comb(n, 2)
    for j in range(len(edges)):
        pos_zero = sum((U >> j & 1) == 0 for U in u)
        neg_one = sum((V >> j & 1) == 1 for V in v)
        actual = Fraction(pos_zero, len(u)) * Fraction(neg_one, len(v))
        assert actual == expected, (n, k, j, actual, expected)
        if n >= 2 * k:
            assert actual > Fraction(3, 8)
    # Each syntactic negative literal enters the natural feasible-leaf set.
    for indices in ([0], [0, 1], [0, len(edges) - 1], list(range(min(3, len(edges))))):
        count = sum(any(not (U >> j & 1) and (V >> j & 1)
                        for j in indices) for U, V in product(u, v))
        natural_union = Fraction(count, len(u) * len(v))
        assert natural_union >= expected
    return expected, len(u) * len(v), len(edges)


def check_nonconstant(n: int, k: int):
    q=k-1
    colors=list(chi for chi in product(range(q), repeat=n) if len(set(chi)) >= 2)
    eq=sum(chi[0]==chi[1] for chi in colors)
    expected_eq=Fraction(q**(n-1)-q,q**n-q)
    assert Fraction(eq,len(colors))==expected_eq
    assert expected_eq < Fraction(1,q)
    return len(colors)


def canonical_matching_matrix(m: int, t: int):
    """1-relation at matching-prefix continuation: S subset of T."""
    positive = [sum(1 << i for i in S) for j in range(min(m, t)+1)
                for S in combinations(range(m), j)]
    negative = list(range(1 << m))
    mat={(s,tt): int(s & tt == s) for s,tt in product(positive,negative)}
    assert len(set(tuple(mat[s,tt] for tt in negative) for s in positive))==len(positive)
    assert len(set(tuple(mat[s,tt] for s in positive) for tt in negative))==(1 << m) if t>=1 else True
    # The diagonal pairs (s,s) form a 1-fooling family. No 1-rectangle
    # may contain two distinct such pairs, as both cross entries would be 1.
    for s,ss in product(positive,repeat=2):
        assert mat[s,s]==1
        if s!=ss:
            assert not(mat[s,ss] and mat[ss,s])
    # A-bit transcript cannot have enough accepting 1-rectangle leaves if
    # 2**bits < size of this fooling family.
    A=sum(comb(m,j) for j in range(min(t,m)+1))
    assert A==len(positive)
    if A>1:
        c=ceil(log2(A))
        assert 2**c>=A and 2**(c-1)<A
    return A, len(mat), ceil(log2(A))


def check_realizations(m: int, k: int):
    n=2*m+k
    q=k-1
    assert q>=2
    edges=[(2*i,2*i+1) for i in range(m)]
    for S in [sum(1<<i for i in C) for j in range(min(m,k//2)+1) for C in combinations(range(m),j)]:
        B={z for i,(a,b) in enumerate(edges) if S >> i & 1 for z in (a,b)}
        B.update(range(2*m,2*m+k-len(B)))
        assert len(B)==k
        assert sum(1<<i for i,(a,b) in enumerate(edges) if a in B and b in B)==S
    for T in range(1<<m):
        chi=[0]*n
        for i,(a,b) in enumerate(edges):chi[b]=(T>>i)&1
        for j in range(q):chi[2*m+j]=j
        assert len(set(chi))==q
        assert sum(1<<i for i,(a,b) in enumerate(edges) if chi[a]!=chi[b])==T
    return (m,k)


def check_bad_leaf_wrapper():
    # Source n=4,k=3: a monotone triangle DNF D, then a redundant
    # syntactic negated edge in C = D OR (D AND NOT x_0).
    n,k=4,3
    edges=list(combinations(range(n),2))
    nodes=[('x',i) for i in range(len(edges))]
    def add(op,l,r):
        nodes.append((op,l,r))
        return len(nodes)-1
    terms=[]
    for clique in combinations(range(n),k):
        e=[j for j,(a,b) in enumerate(edges) if a in clique and b in clique]
        r=e[0]
        for j in e[1:]:r=add('and',r,j)
        terms.append(r)
    D=terms[0]
    for term in terms[1:]:D=add('or',D,term)
    neg=len(nodes)
    nodes.append(('neg',0))
    R=add('and',D,neg)
    root=add('or',D,R)  # left child first
    def tab(x):
        a=[]
        for op,*args in nodes:
            if op=='x': value=x>>args[0]&1
            elif op=='neg': value=1-(x>>args[0]&1)
            elif op=='and': value=a[args[0]]&a[args[1]]
            else: value=a[args[0]]|a[args[1]]
            a.append(value)
        return a
    U=positive_graph_masks(n,k)
    _,V,_=negative_graph_masks(n,k-1)
    assert all(tab(x)[root]==tab(x)[D]==1 for x in U)
    assert all(tab(x)[root]==tab(x)[D]==0 for x in V)
    reversed_nat=0
    for u,v in product(U,V):
        pu,pv=tab(u),tab(v)
        g=root
        while nodes[g][0] not in ('x','neg'):
            op,*a=nodes[g]
            g=next(j for j in a if (pu[j]==1 if op=='or' else pv[j]==0))
        assert nodes[g][0]=='x'  # no reversed terminal on chosen path
        if pu[neg]==1 and pv[neg]==0:
            reversed_nat+=1
            assert pu[R]==1 and pv[R]==0
    return Fraction(reversed_nat,len(U)*len(V)), len(U)*len(V)


def main():
    pairs=0; cases=0; nonconstant=0
    for n,k in [(4,3),(5,3),(6,3),(7,3),(8,3),(8,4)]:
        p,c,e=check_reverse_literal_mass(n,k)
        nc=check_nonconstant(n,k)
        pairs+=c;cases+=1;nonconstant+=nc
        print(f'Natural source mass n={n} k={k}: single reversed literal {p}; '
              f'{c} graph pairs, {e} edges, {nc} nonconstant colorings')
    assert check_reverse_literal_mass(4,3)[0]==Fraction(2,7)
    wrapped,wpairs=check_bad_leaf_wrapper()
    assert wrapped==Fraction(2,7)
    print(f'Redundant-negation wrapper: path defect=0, natural error={wrapped}, {wpairs} pairs')
    membership=0;fooling=0;minbits=0
    for m in range(1,9):
        for t in range(1,5):
            A,num,c=canonical_matching_matrix(m,t)
            membership+=num;fooling+=A;minbits=max(minbits,c)
    for m in range(1,7):
        for k in range(3,8): check_realizations(m,k)
    print(f'Path membership: {32} canonical relations, {membership} entries, '
          f'{fooling} diagonal fooling pairs, max log bound {minbits}')
    print('PASS: natural feasible-leaf mass and deterministic reached-path communication tradeoff')

if __name__=='__main__':
    main()
