#!/usr/bin/env python3
"""Exact graph-input support lower bounds for robust local-oracle circuits."""
from fractions import Fraction
from itertools import combinations, product
from math import comb, factorial
from random import Random


def onto(n,q):
    return sum((-1)**j*comb(q,j)*(q-j)**n for j in range(q+1))


def source(n,k):
    edges=tuple(combinations(range(n),2));q=k-1
    U=frozenset(sum(1<<j for j,(a,b) in enumerate(edges) if a in B and b in B)
                for B in map(set,combinations(range(n),k)))
    V=frozenset(sum(1<<j for j,(a,b) in enumerate(edges) if chi[a]!=chi[b])
                for chi in product(range(q),repeat=n) if len(set(chi))==q)
    assert len(U)==comb(n,k)
    assert len(V)*factorial(q)==onto(n,q)
    return U,V,len(edges)


def exact_source_bounds(n,k,U,V,N):
    q=k-1
    pair_witnesses=[u&~v &((1<<N)-1) for u,v in product(U,V)]
    M=len(pair_witnesses)
    pw=Fraction(k*(k-1),n*(n-1))*Fraction(onto(n-1,q),onto(n,q))
    beta=Fraction(k*(k-1),n*(n-1))*Fraction(factorial(q)*q**(n-k),onto(n,q))
    for e in range(N):
        assert sum(w>>e&1 for w in pair_witnesses)*pw.denominator==pw.numerator*M
        assert sum(w==(1<<e) for w in pair_witnesses)*beta.denominator==beta.numerator*M
    assert pw<=Fraction(k,n*(n-1))
    return pair_witnesses,pw,beta


def exact_measure(witnesses,S):
    return Fraction(sum(not (w&S) for w in witnesses),len(witnesses))


def check_subsets(U,V,N,witnesses,pw,beta,rng):
    total=0; strict=0
    if N<=10: masks=range(1<<N)
    else:
        picked={0,(1<<N)-1}
        for _ in range(180):picked.add(rng.randrange(1<<N))
        for e in range(N):picked.add(((1<<N)-1)^(1<<e))
        masks=sorted(picked)
    for S in masks:
        t=S.bit_count();mu=exact_measure(witnesses,S)
        assert mu>=max(Fraction(0),Fraction(1)-t*pw,(N-t)*beta)
        assert mu>=Fraction(0) and mu<=Fraction(1)
        strict+=int(mu>(N-t)*beta and mu>Fraction(1)-t*pw)
        total+=1
    return total,strict


def guards(U,V,S,N):
    # One singleton-positive oracle per u. Its negative side consists of
    # inputs satisfying the input-only guard made from u's 1s in S.
    U=tuple(sorted(U)); V=tuple(sorted(V))
    masks=tuple(u&S for u in U)
    promises=tuple((frozenset({u}),frozenset(v for v in V if (mask&v)==mask))
                   for u,mask in zip(U,masks))
    union={(u,v) for u,v in product(U,V) if any(u in P and v in Q for P,Q in promises)}
    witness={(u,v) for u,v in product(U,V) if u&~v&S==0}
    assert union==witness
    # Extremal robustness: at u, its singleton oracle and guard are both 1;
    # at v, any positive guard implies its oracle is promised 0.
    for u in U:
        assert any((u&mask)==mask and u in P for mask,(P,Q) in zip(masks,promises))
    for v in V:
        assert all(not ((v&mask)==mask and v not in Q) for mask,(P,Q) in zip(masks,promises))
    return len(union),len(promises)


def random_layers(rng):
    N=5
    U=frozenset(rng.sample([x for x in range(1<<N) if x.bit_count()==3],3))
    V=frozenset(rng.sample([x for x in range(1<<N) if x.bit_count()==2],4))
    S=rng.randrange(1<<N)
    return U,V,S,N


def main():
    rng=Random(9122026)
    pairs=patterns=sharp=0
    for n,k in ((4,3),(5,3),(6,3),(6,4),(7,3),(7,4),(8,4)):
        U,V,N=source(n,k)
        ws,pw,beta=exact_source_bounds(n,k,U,V,N)
        c,st=check_subsets(U,V,N,ws,pw,beta,rng)
        patterns+=c;sharp+=st;pairs+=len(ws)
        if n<=6:
            for S in [0,1,(1<<N)-1,rng.randrange(1<<N)]:
                guards(U,V,S,N)
        print(f'n={n},k={k}: N={N}, |U x V|={len(ws)}, '+
              f'witness mass={pw}, unique={beta}, edge-sets tested={c}')
    random_cases=0
    for z in range(400):
        U,V,S,N=random_layers(rng)
        c,r=guards(U,V,S,N)
        assert c==sum(u&~v&S==0 for u,v in product(U,V))
        random_cases+=1
    # Exact zero-locality necessity of every original graph input for n=4,k=3:
    U,V,N=source(4,3)
    ws,pw,beta=exact_source_bounds(4,3,U,V,N)
    for j in range(N):
        assert exact_measure(ws,((1<<N)-1)^(1<<j))>0
    print(f'PASS: {pairs} source hard pairs, {patterns} edge-support samples; '
          f'{random_cases} constructed exact-locality CLOs, {sharp} strict bounds')

if __name__=='__main__':main()
