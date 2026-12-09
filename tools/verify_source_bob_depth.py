#!/usr/bin/env python3
"""Finite exact checks for the source A_d exponent and universal KW scan depth."""
from itertools import combinations, product, permutations
from random import Random
from math import comb, sqrt, log2
from fractions import Fraction


def edge_index(n):
    return list(combinations(range(n), 2))


def clique_bits(edges, B):
    B=set(B)
    return sum(1<<i for i,(a,b) in enumerate(edges) if a in B and b in B)


def negative_bits(edges, chi):
    return sum(1<<i for i,(a,b) in enumerate(edges) if chi[a]!=chi[b])


def canonical_negative(n,k,B,collision):
    """Source onto k-1 coloring with only the selected pair a monochromatic edge inside B."""
    a,b=collision
    assert a in B and b in B
    q=k-1
    chi=[0]*n
    unique=[z for z in B if z not in collision]
    assert len(unique)==k-2
    chi[a]=chi[b]=0
    for color,z in enumerate(unique,1):
        chi[z]=color
    assert set(chi)==set(range(q))
    return chi


def scan_pair(u,v,order):
    """Count actual 1/0 KW moves and AND/Bob decisions in the scan wrapper."""
    depth = 0
    bob = 0
    seen = set()
    for e in order:
        depth += 1  # at F_i root OR (Alice)
        if u >> e & 1:
            bob += 1
            depth += 1 # at the AND (Bob)
            if not (v >> e & 1):
                return depth,bob,e,seen
            seen.add(e)
    raise AssertionError('No oriented KW witness')


def exhaustive(n,k,orders):
    edges=edge_index(n); N=len(edges); c=comb(k,2)
    U=[clique_bits(edges,B) for B in combinations(range(n),k)]
    assert len(U)==comb(n,k)
    q=k-1
    negatives={negative_bits(edges,chi) for chi in product(range(q),repeat=n) if len(set(chi))==q}
    assert negatives
    paths=0; maxima=[]; guaranteed=0
    for order in orders:
        assert sorted(order)==list(range(N))
        max_b=max_d=0
        for u,v in product(U,negatives):
            d,b,e,_=scan_pair(u,v,order)
            assert u>>e&1 and not(v>>e&1)
            assert b<=c and d<=N+c
            max_b=max(max_b,b);max_d=max(max_d,d)
            paths+=1
        # Independent matching witness: choose a clique containing the last scanned edge
        last=edges[order[-1]]
        B=tuple(sorted(set(last)|set(i for i in range(n) if i not in last) & set(range(n))))
        B=tuple(list(last)+[i for i in range(n) if i not in last][:k-2])
        assert len(B)==k
        negative=negative_bits(edges,canonical_negative(n,k,B,last))
        positive=clique_bits(edges,B)
        d,b,e,_=scan_pair(positive,negative,order)
        assert e==order[-1] and b==c and d==N+c
        assert (max_b,max_d)==(c,N+c)
        maxima.append((max_b,max_d))
        guaranteed+=1
    return paths, guaranteed, N,c,len(negatives)


def stress_large(n,k,seed):
    edges=edge_index(n);N=len(edges);c=comb(k,2)
    rng=Random(seed)
    for j in range(200):
        order=list(range(N));rng.shuffle(order)
        last=edges[order[-1]]
        B=tuple(last)+tuple(rng.sample([i for i in range(n) if i not in last],k-2))
        v=negative_bits(edges,canonical_negative(n,k,B,last))
        u=clique_bits(edges,B)
        d,b,e,_=scan_pair(u,v,order)
        assert (b,d,e)==(c,N+c,order[-1])
    return 200


def compare_source_version_exponents():
    cases=0
    for k in [5,8,16,64,256,1024]:
        for B in range(0,20):
            d=2**B
            # Algebraic contrast only: journal theorem statement versus
            # revised arXiv theorem and the journal's displayed proof.
            # The numeric comparison does NOT prove the stronger bound.
            journal=sqrt(k/d)
            proof_supported=sqrt(k)/d
            assert journal+1e-15>=proof_supported
            assert abs(journal/proof_supported-sqrt(d))<=1e-8*max(1,sqrt(d))
            cases+=1
    # log-depth conditional algebra check for arbitrary c>0 is symbolic in note
    return cases


def main():
    pairs=orders=0
    specs=[(4,3),(5,3),(6,3),(6,4),(7,3),(7,4),(8,4)]
    rng=Random(20261209)
    for n,k in specs:
        N=comb(n,2)
        samples=[]
        if n==4:
            samples=list(permutations(range(N)))
        else:
            samples=[tuple(range(N)),tuple(reversed(range(N)))]
            for j in range(6):
                order=list(range(N));rng.shuffle(order);samples.append(tuple(order))
        x,y,NN,c,neg=exhaustive(n,k,samples)
        pairs+=x;orders+=y
        print(f'n={n},k={k}: all {y} orderings attain B={c},D={NN+c}; '+
              f'{x} exhaustive hard pairs, {neg} negative graphs')
    extra=stress_large(50,8,42042)+stress_large(200,20,42220)
    parameters=compare_source_version_exponents()
    print(f'Checks: {orders} orderings, {pairs} full hard pairs, '+
          f'{extra} explicit large constructions, {parameters} exponent comparisons')
    print('PASS: sharp source branching B=binom(k,2), depth N+binom(k,2), and source-version exponent comparison (not a proof of stronger claim)')


if __name__=='__main__':
    main()
