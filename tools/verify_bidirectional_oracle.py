#!/usr/bin/env python3
"""Exact finite tests for two-sided CLO accepting/rejecting certificates.

All domains are explicitly enumerated, not succinct source CLIQUE claims.
"""
from fractions import Fraction
from itertools import combinations, product
from random import Random


def evaluate(nodes, root, x, assignment):
    val = []
    for op, *a in nodes:
        if op == 'x': z = (x >> a[0]) & 1
        elif op == 'y': z = (assignment >> a[0]) & 1
        elif op == 'const': z = a[0]
        elif op == 'and': z = val[a[0]] & val[a[1]]
        elif op == 'or': z = val[a[0]] | val[a[1]]
        else: raise ValueError(op)
        val.append(z)
    return val[root]


def le(a, b): return a & b == a


def admissible(U,V, promises):
    return all(not le(u, v) for u in U for v in V) and all(P <= set(U) and Q <= set(V) for P,Q in promises)


def robust(nodes, root, U, V, promises):
    if not admissible(U,V,promises): return False
    R = len(promises)
    for u in U:
        lo = sum(1 << j for j,(P,Q) in enumerate(promises) if any(le(p,u) for p in P))
        if not evaluate(nodes,root,u,lo): return False
    for v in V:
        hi = sum(1 << j for j,(P,Q) in enumerate(promises) if not any(le(v,q) for q in Q))
        if evaluate(nodes,root,v,hi): return False
    return True


def certificates(nodes,root,U,V,promises):
    R=len(promises); full=(1<<R)-1
    pos={}; neg={}
    for u in U:
        J=sum(1<<j for j,(P,Q) in enumerate(promises) if u in P)
        candidates=tuple(z for z in range(1<<R) if (z & J)==z and evaluate(nodes,root,u,z))
        assert candidates
        pos[u]=tuple(sorted(candidates,key=lambda z:(z.bit_count(),z)))
    for v in V:
        I=sum(1<<j for j,(P,Q) in enumerate(promises) if v in Q)
        candidates=tuple(z for z in range(1<<R) if (z & I)==z and not evaluate(nodes,root,v,full^z))
        assert candidates
        neg[v]=tuple(sorted(candidates,key=lambda z:(z.bit_count(),z)))
    return pos,neg


def probabilities(points, rng):
    w={x:rng.randrange(1,8) for x in points}
    z=sum(w.values());return {x:Fraction(a,z) for x,a in w.items()}


def locality(promises,U,V,p,q):
    return sum((p[u]*q[v] for u,v in product(U,V) if any(u in P and v in Q for P,Q in promises)),Fraction(0))


def transformed(promises,U,V,K,Z):
    return tuple((frozenset(u for u in U if K[u] >> j & 1),
                  frozenset(v for v in V if Z[v] >> j & 1)) for j in range(len(promises)))


def clip(nodes,root,promises,U,V,K,Z,d,e):
    assert d>=1 and e>=1
    Hp=frozenset(u for u in U if K[u].bit_count()>d)
    Hn=frozenset(v for v in V if Z[v].bit_count()>e)
    P0=transformed(promises,U,V,K,Z)
    P1=tuple((P-Hp,Q-Hn) for P,Q in P0)+((Hp,frozenset(V)),(frozenset(U),Hn))
    R=len(promises)
    add=list(nodes)
    add.append(('y',R)); idp=len(add)-1
    add.append(('or',root,idp)); t=len(add)-1
    add.append(('y',R+1)); idn=len(add)-1
    add.append(('and',t,idn)); r=len(add)-1
    return tuple(add),r,P1,Hp,Hn


def test_instance(nodes,root,U,V,promises,rng):
    assert robust(nodes,root,U,V,promises)
    pos,neg=certificates(nodes,root,U,V,promises)
    p=probabilities(U,rng);q=probabilities(V,rng)
    mu=locality(promises,U,V,p,q)
    checks=0;partial=0;strict=0
    for choice in range(3):
        K={u:pos[u][0] if choice==0 else rng.choice(pos[u]) for u in U}
        Z={v:neg[v][0] if choice==0 else rng.choice(neg[v]) for v in V}
        sparse=transformed(promises,U,V,K,Z)
        assert robust(nodes,root,U,V,sparse)
        nu=locality(sparse,U,V,p,q)
        collision=sum((p[u]*q[v] for u,v in product(U,V) if K[u]&Z[v]),Fraction(0))
        assert nu==collision<=mu
        strict += int(nu<mu)
        assert all(sum(u in P for P,Q in sparse)==K[u].bit_count() for u in U)
        assert all(sum(v in Q for P,Q in sparse)==Z[v].bit_count() for v in V)
        for d,e in ((1,1),(1,2),(2,1),(2,2),(3,3)):
            compiled,newroot,newprom,Hp,Hn=clip(nodes,root,promises,U,V,K,Z,d,e)
            assert robust(compiled,newroot,U,V,newprom)
            assert len(compiled)==len(nodes)+4
            assert all(sum(u in P for P,Q in newprom)<=d+1 for u in U)
            assert all(sum(v in Q for P,Q in newprom)<=e+1 for v in V)
            delta_p=sum((p[u] for u in Hp),Fraction(0))
            delta_n=sum((q[v] for v in Hn),Fraction(0))
            low=sum((p[u]*q[v] for u,v in product(U-Hp,V-Hn) if K[u]&Z[v]),Fraction(0))
            new_mu=locality(newprom,U,V,p,q)
            assert new_mu==low+delta_p+delta_n-delta_p*delta_n
            assert new_mu<=nu+delta_p+delta_n-delta_p*delta_n
            if Hp and Hn: partial+=1
            checks+=1
    return checks,partial,strict


def guard_fixture(rng):
    width=5
    layerp=[x for x in range(1<<width) if x.bit_count()==3]
    layern=[x for x in range(1<<width) if x.bit_count()==2]
    U=frozenset(rng.sample(layerp,rng.randrange(2,5)))
    V=frozenset(rng.sample(layern,rng.randrange(2,5)))
    nodes=[('x',i) for i in range(width)]
    promises=[];groups=[]
    for u in sorted(U):
        bit=rng.choice([i for i in range(width) if u>>i&1])
        L=rng.randrange(1,3)
        J=[]
        for _ in range(L):
            j=len(promises);J.append(j)
            promises.append((frozenset({u}),frozenset(v for v in V if v>>bit&1)))
        groups.append((bit,J))
    for j in range(len(promises)): nodes.append(('y',j))
    terms=[]
    for bit,J in groups:
        g=bit
        for j in J:
            nodes.append(('and',g,width+j));g=len(nodes)-1
        terms.append(g)
    root=terms[0]
    for t in terms[1:]:
        nodes.append(('or',root,t));root=len(nodes)-1
    # Larger promises preserve robustness, can introduce selector alternatives.
    exp=[]
    for P,Q in promises:
        exp.append((frozenset(set(P)|{u for u in U if rng.random()<.15}),
                    frozenset(set(Q)|{v for v in V if rng.random()<.10})))
    return tuple(nodes),root,U,V,tuple(exp)


def conflict_fixture():
    # Min-cardinality positive support {0} collides, but the larger {1,2}
    # has zero collision with the unique negative rejecting support {0}.
    nodes=(('x',0),('x',1),('y',0),('y',1),('y',2),
           ('and',0,2),('and',3,4),('and',1,6),('or',5,7))
    U=frozenset({3});V=frozenset({1})
    P=((frozenset({3}),frozenset({1})),
       (frozenset({3}),frozenset()),
       (frozenset({3}),frozenset()))
    assert robust(nodes,8,U,V,P)
    pos,neg=certificates(nodes,8,U,V,P)
    assert pos[3][0]==1 and neg[1][0]==1
    # Note: mask 0b110 denotes the two larger-support oracle indices.
    assert 0b110 in pos[3]
    assert locality(transformed(P,U,V,{3:1},{1:1}),U,V,{3:Fraction(1)},{1:Fraction(1)})==1
    assert locality(transformed(P,U,V,{3:0b110},{1:1}),U,V,{3:Fraction(1)},{1:Fraction(1)})==0
    return 1



def source_guard_fixture(n,k,rng):
    from itertools import combinations
    edges=list(combinations(range(n),2))
    U=frozenset(sum(1<<i for i,(a,b) in enumerate(edges) if a in B and b in B)
                for B in map(set,combinations(range(n),k)))
    V=frozenset(sum(1<<i for i,(a,b) in enumerate(edges) if chi[a]!=chi[b])
                for chi in product(range(k-1),repeat=n) if len(set(chi))==k-1)
    N=len(edges)
    nodes=[('x',i) for i in range(N)]+[('y',j) for j in range(len(U))]
    P=[]; terms=[]
    for j,u in enumerate(sorted(U)):
        e=rng.choice([i for i in range(N) if u>>i&1])
        P.append((frozenset({u}),frozenset(v for v in V if v>>e&1)))
        nodes.append(('and',e,N+j));terms.append(len(nodes)-1)
    root=terms[0]
    for term in terms[1:]:
        nodes.append(('or',root,term));root=len(nodes)-1
    return tuple(nodes),root,U,V,tuple(P)

def main():
    rng=Random(12092026)
    total=both=strict=0
    for i in range(450):
        args=guard_fixture(rng)
        c,b,s=test_instance(*args,rng)
        total+=c;both+=b;strict+=s
    for n,k in ((4,3),(5,3),(5,4)):
        a=source_guard_fixture(n,k,rng)
        c,b,s=test_instance(*a,rng)
        total+=c;both+=b;strict+=s
    assert conflict_fixture()
    assert both>0 and strict>0
    print(f'PASS: 450 random + 3 source CLIQUE DAGs, {total} two-sided clipping checks')
    print(f'{both} two-sided nonempty exceptional cases; {strict} strict locality reductions')
    print('One-positive fixture: minimum cardinality yields locality 1; a size-two support yields 0')

if __name__=='__main__':main()
