#!/usr/bin/env python3
"""Finite labelled sunflower checks and the assignment-dependent error barrier."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations, product
from math import comb, factorial
from random import Random


@lru_cache(None)
def edges(n):
    return tuple(combinations(range(n), 2))


@lru_cache(None)
def clique(n, S):
    return sum(1 << j for j, (a,b) in enumerate(edges(n)) if S>>a&1 and S>>b&1)


def graph(n, chi):
    return sum(1 << j for j,(a,b) in enumerate(edges(n)) if chi[a] != chi[b])


@lru_cache(None)
def domain(n,k):
    U = tuple(clique(n, sum(1<<i for i in B)) for B in combinations(range(n),k))
    V = tuple(sorted({graph(n,chi) for chi in product(range(k-1),repeat=n)
                      if len(set(chi)) == k-1}))
    return U,V


def cols(R):
    return tuple(sum(1<<a for a in range(1<<R) if a>>j&1) for j in range(R))


def normalize(sets):
    sets = {S if S.bit_count()>=2 else 0 for S in sets}
    return {S for S in sets if not any(T!=S and T&S==T for T in sets)}


def labelled(nodes,n,R,ell,p):
    """Exact OR-factor by graph support, then prune separately per guard."""
    all_y=(1<<(1<<R))-1; Y=cols(R)
    M=(p-1)**ell*factorial(ell)
    fams=[]; drops=[]; flowers=[]; W=0
    for op,*a in nodes:
        if op=='x':
            e=edges(n)[a[0]]; raw=[((1<<e[0])|(1<<e[1]),all_y)]
        elif op=='y': raw=[(0,Y[a[0]])]
        elif op=='c': raw=[(0,all_y)] if a[0] else []
        elif op=='or': raw=list(fams[a[0]])+list(fams[a[1]])
        elif op=='and':
            raw=[]
            for (S,h),(T,g) in product(fams[a[0]],fams[a[1]]):
                if not h&g: continue
                if (S|T).bit_count()>ell: drops.append(S|T)
                else: raw.append((S|T,h&g))
        else: raise ValueError(op)
        by_set=defaultdict(int)
        for S,h in raw: by_set[S]|=h
        groups=defaultdict(set)
        for S,h in by_set.items():
            if h: groups[h].add(S)
        W=max(W,len(groups))
        out=[]
        for h,sets in groups.items():
            sets=normalize(sets)
            while len(sets)>M:
                for flower in combinations(sorted(sets),p):
                    core=flower[0]&flower[1]
                    if all(A&B==core for A,B in combinations(flower,2)):
                        flowers.append((flower,core if core.bit_count()>=2 else 0))
                        sets=normalize((sets-set(flower))|{core})
                        break
                else: raise AssertionError('missing sunflower')
            out.extend((S,h) for S in sorted(sets))
        fams.append(tuple(out))
    W=max(1,W)
    assert all(len(fam)<=W*M for fam in fams)
    assert len(drops)<=len(nodes)*(W*M)**2
    assert len(flowers)<=len(nodes)*(W*M)**2
    return fams,W,drops,flowers


def table(nodes,x,R):
    all_y=(1<<(1<<R))-1; Y=cols(R); out=[]
    for op,*a in nodes:
        if op=='x': z=all_y if x>>a[0]&1 else 0
        elif op=='y': z=Y[a[0]]
        elif op=='c': z=all_y if a[0] else 0
        elif op=='and': z=out[a[0]]&out[a[1]]
        elif op=='or': z=out[a[0]]|out[a[1]]
        else: raise ValueError(op)
        out.append(z)
    return out


def app(n,family,x):
    z=0
    for S,h in family:
        C=clique(n,S)
        if C&x==C: z|=h
    return z


def uniform_events(n,k,nodes,root,R,ell,p):
    U,V=domain(n,k)
    fams,W,drops,flowers=labelled(nodes,n,R,ell,p)
    Cmask={S:clique(n,S) for S in drops}
    badU={u for u in U if any(c&u==c for c in Cmask.values())}
    badV={v for v in V if any(clique(n,C)&v==clique(n,C) and
          all(clique(n,S)&v!=clique(n,S) for S in flower) for flower,C in flowers)}
    nvals=0; actualU=set(); actualV=set()
    for positive,side in ((True,U),(False,V)):
        for x in side:
            exact=table(nodes,x,R)
            for g,fam in enumerate(fams):
                approx=app(n,fam,x)
                if positive and exact[g]&~approx:
                    actualU.add(x); assert x in badU
                if not positive and approx&~exact[g]:
                    actualV.add(x); assert x in badV
                nvals+=1<<R
    q=k-1; M=(p-1)**ell*factorial(ell)
    rho=F(len(V)*factorial(q),q**n)
    a=F(comb(n-ell-1,k-ell-1),comb(n,k))
    r=F(comb(ell,2),q)
    assert F(len(badU),len(U))<=len(nodes)*(W*M)**2*a
    assert F(len(badV),len(V))<=len(nodes)*(W*M)**2*r**p/rho
    return fams[root],W,len(drops),len(flowers),nvals,badU,badV,len(actualU),len(actualV)


def test_uniform():
    rng=Random(20261210); total=Counter()
    for n,k in ((4,3),(5,3),(6,4),(7,4)):
        R=3
        for ell,p in ((2,2),(2,3),(k-1,2)):
            for _ in range(12):
                nodes=[('x',i) for i in range(len(edges(n)))]+[('y',j) for j in range(R)]+[('c',0),('c',1)]
                # Include a common guard and an OR of many edge indicators.
                g=0
                for j in range(1,len(edges(n))):
                    nodes.append(('or',g,j)); g=len(nodes)-1
                nodes.append(('and',g,len(edges(n)))); g=len(nodes)-1
                for j in range(12):
                    nodes.append((rng.choice(('and','or')),rng.randrange(len(nodes)),rng.randrange(len(nodes))))
                nodes.append(('or',g,len(nodes)-1))
                z=uniform_events(n,k,nodes,len(nodes)-1,R,ell,p)
                total.update(circuits=1,drops=z[2],flowers=z[3],gate_vectors=z[4],actual_losses=z[7],actual_gains=z[8])
    # Pure-oracle factoring: an AND of ORs has many min supports but one guard.
    R=8; nodes=[('y',j) for j in range(R)]
    roots=[]
    for j in range(0,R,2): nodes.append(('or',j,j+1)); roots.append(len(nodes)-1)
    root=roots[0]
    for g in roots[1:]: nodes.append(('and',root,g)); root=len(nodes)-1
    nodes.append(('x',0)); nodes.append(('and',root,len(nodes)-1))
    fam,W,_,_=labelled(nodes,4,R,2,2)
    assert W==1 and len(fam[-1])==1
    count=sum(all(a>>(2*i)&3 in (1,2) for i in range(R//2)) for a in range(1<<R))
    assert count==2**(R//2)
    assert total['drops'] and total['flowers'] and total['actual_gains']
    print('Uniform labelled approximation:',dict(total),'; pure-guard fixture:',count,'minimal supports, W=1')


def fold(nodes,op,ids):
    assert ids
    g=ids[0]
    for h in ids[1:]: nodes.append((op,g,h)); g=len(nodes)-1
    return g


def test_robust():
    rng=Random(271828); total=Counter()
    for n,k in ((4,3),(5,3),(6,3),(6,4),(7,4)):
        U,V=domain(n,k); E=edges(n)
        for _ in range(8):
            order=list(range(n)); rng.shuffle(order)
            classes={v:i%(k-1) for i,v in enumerate(order)}
            guards=[j for j,(a,b) in enumerate(E) if classes[a]==classes[b]]
            R=len(guards); assert R<=6
            K={u:next(i for i,j in enumerate(guards) if u>>j&1) for u in U}
            hi={v:sum(1<<i for i,j in enumerate(guards) if not v>>j&1) for v in V}
            nodes=[('x',j) for j in range(len(E))]+[('y',j) for j in range(R)]
            terms=[]
            for i,j in enumerate(guards): nodes.append(('and',j,len(E)+i)); terms.append(len(nodes)-1)
            root=fold(nodes,'or',terms)
            fam,W,nd,nf,ev,badU,badV,_,_=uniform_events(n,k,nodes,root,R,2,2)
            assert all(table(nodes,u,R)[root]>>(1<<K[u])&1 for u in U)
            assert all(not (table(nodes,v,R)[root]>>hi[v]&1) for v in V)
            # Check pointwise transfer from each good positive's chosen labelled term.
            eta=F(sum(v&1==1 for v in V),len(V))
            mu=F(sum(v>>guards[K[u]]&1 for u,v in product(U,V)),len(U)*len(V))
            for u in U:
                if u in badU: continue
                S,h=next((S,h) for S,h in fam if clique(n,S)&u==clique(n,S) and h>>(1<<K[u])&1)
                for v in V:
                    if v not in badV and clique(n,S)&v==clique(n,S):
                        assert v>>guards[K[u]]&1
            assert mu>=F(len(U)-len(badU),len(U))*max(0,eta-F(len(badV),len(V)))
            total.update(circuits=1,hard_pairs=len(U)*len(V),gate_vectors=ev)
    print('Robust source guard circuits:',dict(total))


def test_adaptive():
    total=Counter()
    for n,q in ((6,2),(8,2),(8,3),(10,2),(10,3),(12,2)):
        m=n//2; p=2; M=2*(p-1)**2
        es=edges(n); match=[es.index((2*j,2*j+1)) for j in range(m)]
        counts=Counter()
        for chi in product(range(q),repeat=n):
            if len(set(chi))==q:
                counts[sum(1<<j for j in range(m) if chi[2*j]==chi[2*j+1])]+=1
        den=sum(counts.values())
        def onto(a): return sum((-1)**j*comb(q,j)*(q-j)**a for j in range(q+1))
        assert den==onto(n)
        fixed=[]
        for Y in range(1<<m):
            nodes=[('x',e) for e in match]
            ids=[j for j in range(m) if Y>>j&1]
            if ids: root=fold(nodes,'or',ids)
            else: nodes.append(('c',0)); root=len(nodes)-1
            fam,_,_,_=labelled(nodes,n,0,2,p)
            assert (fam[root]==((0,1),))==(Y.bit_count()>M)
            mass=F(sum(c for B,c in counts.items() if Y&B==Y),den)
            assert mass==F(onto(n-Y.bit_count()),den)
            if Y.bit_count()>M: fixed.append(mass)
            total['fixed_assignments']+=1
        adaptive=F(sum(c for B,c in counts.items() if B.bit_count()>M),den)
        assert adaptive>0
        total.update(domains=1,onto_colorings=den,adaptive_failures=adaptive*den)
        print(f'Adaptive matching n={n},q={q}: adaptive error={adaptive}, largest fixed error={max(fixed)}')
    print('Matching tests:',dict(total))


def test_product_width():
    total=Counter()
    for m in (1,2,3):
        for r in (2,3,4):
            R=m*r; ell=2*m; k=ell+1; n=2*R+k
            es=edges(n); match=[es.index((2*j,2*j+1)) for j in range(R)]
            nodes=[('x',e) for e in match]+[('y',j) for j in range(R)]
            groups=[]
            for i in range(m):
                terms=[]
                for j in range(i*r,(i+1)*r):
                    nodes.append(('and',j,R+j)); terms.append(len(nodes)-1)
                groups.append(fold(nodes,'or',terms))
            root=fold(nodes,'and',groups)
            fam,W,drops,flowers=labelled(nodes,n,R,ell,2)
            assert W==r**m==len(fam[root]) and not drops and not flowers
            tuples=list(product(range(r),repeat=m))
            Ys=[sum(1<<(i*r+j) for i,j in enumerate(T)) for T in tuples]
            for a,T in enumerate(tuples):
                chosen={v for i,j in enumerate(T) for v in (2*(i*r+j),2*(i*r+j)+1)}
                chosen.update(range(2*R,2*R+k-len(chosen)))
                assert len(chosen)==k
                u=clique(n,sum(1<<v for v in chosen))
                exact=table(nodes,u,R)[root]
                assert exact==app(n,fam[root],u)
                for b,y in enumerate(Ys):
                    assert (exact>>y&1)==(a==b)
                    total['diagonal_matrix_entries']+=1
            total.update(circuits=1,distinct_root_labels=r**m)
    print('Exact product-width barrier:',dict(total))


if __name__=='__main__':
    test_uniform()
    test_robust()
    test_adaptive()
    test_product_width()
    print('PASS: uniform guarded approximation and adaptive-fixing barrier')
