#!/usr/bin/env python3
"""Exact finite proof-audit for accepting-support sparsification and clipping."""
from fractions import Fraction
from itertools import combinations, product
from math import comb
from random import Random


def ev(nodes,root,x,y):
    out=[]
    for op,*a in nodes:
        if op=='x':v=x>>a[0]&1
        elif op=='y':v=y[a[0]]
        elif op=='and':v=out[a[0]]&out[a[1]]
        elif op=='or':v=out[a[0]]|out[a[1]]
        else:raise ValueError(op)
        out.append(v)
    return out[root]


def lo(P,x):return int(any(u&x==u for u in P))
def hi(Q,x):return int(not any(x&v==x for v in Q))


def robust(nodes,root,U,V,ps):
    return (all(ev(nodes,root,u,tuple(lo(P,u) for P,Q in ps)) for u in U)
        and all(not ev(nodes,root,v,tuple(hi(Q,v) for P,Q in ps)) for v in V))


def pairs(U,V,ps):
    return {(u,v) for u,v in product(U,V) if any(u in P and v in Q for P,Q in ps)}


def selectors(nodes,root,U,ps):
    R=len(ps); answer={}
    for u in U:
        J=[j for j,(P,Q) in enumerate(ps) if u in P]
        valid=next((frozenset(S) for d in range(len(J)+1)
          for S in combinations(J,d)
          if ev(nodes,root,u,tuple(int(j in S) for j in range(R)))),None)
        assert valid is not None
        answer[u]=valid
    return answer


def clip(nodes,root,U,V,ps,K,d):
    assert d>=1
    R=len(ps);old=pairs(U,V,ps)
    effective=tuple((frozenset(u for u in U if j in K[u]),Q)
                    for j,(P,Q) in enumerate(ps))
    assert all(K[u]<=frozenset(j for j,(P,Q) in enumerate(ps) if u in P)
               and ev(nodes,root,u,tuple(int(j in K[u]) for j in range(R))) for u in U)
    assert robust(nodes,root,U,V,effective)
    assert pairs(U,V,effective)<=old
    assert all(sum(u in P for P,Q in effective)==len(K[u]) for u in U)
    H=frozenset(u for u in U if len(K[u])>d)
    trimmed=tuple((P-H,Q) for P,Q in effective)+((H,V),)
    new_nodes=tuple(nodes)+(('y',R),('or',root,len(nodes)))
    new_root=len(new_nodes)-1
    assert robust(new_nodes,new_root,U,V,trimmed)
    assert all(sum(u in P for P,Q in trimmed)<=d for u in U)
    oldpairs=pairs(U,V,effective)
    newpairs=pairs(U,V,trimmed)
    exception=set(product(H,V))-oldpairs
    assert newpairs==(oldpairs-set(product(H,V)))|set(product(H,V))
    scale=len(U)*len(V)
    mu=Fraction(len(old),scale)
    nu=Fraction(len(oldpairs),scale)
    mu2=Fraction(len(newpairs),scale)
    zeta=Fraction(len(exception),scale)
    delta=Fraction(len(H),len(U))
    assert mu2==nu+zeta and zeta<=delta and nu<=mu
    assert mu2<=mu+delta
    assert len(new_nodes)==len(nodes)+2
    return H,(mu,nu,mu2,zeta,delta)


def make_dag(width,groups):
    # groups consists of (guard-bit, list-of-independent-oracle-indexes)
    bits=sorted(set(i for i,J in groups))
    N=sum(len(J) for i,J in groups)
    nodes=[('x',i) for i in bits]+[('y',j) for j in range(N)]
    ix={i:j for j,i in enumerate(bits)}
    terms=[]
    for bit,J in groups:
        r=ix[bit]
        for j in J:
            nodes.append(('and',r,len(bits)+j));r=len(nodes)-1
        terms.append(r)
    root=terms[0]
    for t in terms[1:]:
        nodes.append(('or',root,t));root=len(nodes)-1
    return tuple(nodes),root


def make_instance(width,U,V,loads,rng):
    groups=[];ps=[];truth={};j=0
    for u,load in zip(sorted(U),loads):
        bit=rng.choice([bit for bit in range(width) if u>>bit&1])
        J=tuple(range(j,j+load));j+=load
        groups.append((bit,J));truth[u]=frozenset(J)
        ps.extend((frozenset((u,)),frozenset(v for v in V if v>>bit&1)) for idx in J)
    nodes,root=make_dag(width,groups)
    return nodes,root,tuple(ps),truth


def redundant_support_example():
    # Syntactically used but unnecessary promises can inflate the raw overlap.
    U=frozenset((0b0011,0b1100))
    V=frozenset((0b0001,0b0010,0b0100,0b1000))
    nodes,root=make_dag(4,[(0,(0,)),(1,(1,)),(2,(2,))])
    ps=((frozenset((0b0011,)),frozenset((0b0001,))),
        (frozenset((0b0011,)),frozenset((0b0010,))),
        (frozenset((0b1100,)),frozenset((0b0100,))))
    assert robust(nodes,root,U,V,ps)
    assert max(sum(u in P for P,Q in ps) for u in U)==2
    K=selectors(nodes,root,U,ps)
    assert all(len(S)==1 for S in K.values())
    H,(mu,nu,mu_new,zeta,delta)=clip(nodes,root,U,V,ps,K,1)
    assert not H and mu==Fraction(3,8) and nu==Fraction(1,4)
    assert mu_new==nu and zeta==delta==0
    return mu,nu


def exact_source(rng):
    n,k=5,3;edges=list(combinations(range(n),2))
    U=frozenset(sum(1<<j for j,(a,b) in enumerate(edges) if a in B and b in B)
                for B in map(set,combinations(range(n),k)))
    V=frozenset(sum(1<<j for j,(a,b) in enumerate(edges) if chi[a]!=chi[b])
                for chi in product(range(k-1),repeat=n) if len(set(chi))==k-1)
    nodes,root,ps,truth=make_instance(len(edges),U,V,[1+i%3 for i in range(len(U))],rng)
    assert len(U)==10 and len(V)==15 and len(ps)==19
    assert robust(nodes,root,U,V,ps)
    assert selectors(nodes,root,U,ps)==truth
    results=[]
    for d in (1,2,3):
        H,t=clip(nodes,root,U,V,ps,truth,d)
        results.append((d,len(H),str(t[2])))
    assert [x[1] for x in results]==[6,3,0]
    return len(U),len(V),len(ps),results


def random_cases():
    rng=Random(17092026);domains=clippings=mixed=0
    for width in (4,5):
        weight2=[x for x in range(1<<width) if x.bit_count()==2]
        for _ in range(420):
            U=frozenset(rng.sample(weight2,rng.randrange(1,min(5,len(weight2))+1)))
            Vopts=[v for v in range(1<<width) if all(u&v!=u for u in U)]
            V=frozenset(rng.sample(Vopts,rng.randrange(1,min(6,len(Vopts))+1)))
            loads=[rng.randrange(1,5) for u in U]
            nodes,root,ps,truth=make_instance(width,U,V,loads,rng)
            assert robust(nodes,root,U,V,ps)
            chosen=selectors(nodes,root,U,ps)
            assert chosen==truth
            domains+=1
            for d in (1,2,3,4):
                H,info=clip(nodes,root,U,V,ps,chosen,d)
                clippings+=1
                if H and H!=U:mixed+=1
    return domains,clippings,mixed


def counting_quantile():
    rng=Random(11020);count=0
    for R in range(1,6):
        for _ in range(1000):
            ws=[rng.randrange(7) for j in range(1<<R)]
            total=sum(ws)
            if not total:continue
            p={j:Fraction(w,total) for j,w in enumerate(ws) if w}
            for d in range(R+1):
                A=Fraction(rng.randrange(1,8),20)
                heavy=sum((q for q in p.values() if q>A),Fraction(0))
                mass=sum((q for j,q in p.items() if j.bit_count()<=d),Fraction(0))
                M=sum(comb(R,j) for j in range(d+1))
                assert mass<=M*A+heavy
                count+=1
    for exponent in (1,2,3,5):
        for ell in (16,64,128,256,1024):
            d=ell//(64*(exponent+1))
            assert (exponent+1)*d-ell/16-.75 <= -3*ell/64-.75+1e-12
    return count


if __name__=='__main__':
    redundant=redundant_support_example()
    a=exact_source(Random(12))
    b=random_cases()
    c=counting_quantile()
    print('Redundant raw-overlap normalization (locality before/after):', redundant)
    print('CLIQUE source n=5,k=3: positives, negatives, oracles, tail thresholds',a)
    print('Mixed-support finite instances: domains, robust clippings, nontrivial partial tails',b)
    print('Exact rational quantile inequalities',c)
    print('PASS: support sparsification, exception-oracle locality, source examples and quantiles')
