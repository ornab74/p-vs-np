#!/usr/bin/env python3
"""Finite reference for exact monotone-CLO KW transcript unfolding."""
from collections import defaultdict
from itertools import product
from math import comb
from random import Random


def evaluate(nodes, x, oracle=()):
    vals=[]
    for op,*a in nodes:
        if op=='x': val=(x>>a[0])&1
        elif op=='neg': val=1-((x>>a[0])&1)
        elif op=='const': val=a[0]
        elif op=='oracle': val=oracle[a[0]]
        elif op=='and': val=vals[a[0]] & vals[a[1]]
        elif op=='or': val=vals[a[0]] | vals[a[1]]
        else: raise ValueError(op)
        vals.append(val)
    return vals


def unfold(nodes, root, U, V):
    U,V=frozenset(U),frozenset(V)
    if not U or not V or any(u&v==u for u,v in product(U,V)):
        raise ValueError('Hard sets must be nonempty and monotonically separable')
    vals={a:evaluate(nodes,a) for a in U|V}
    out=[]; promises=[]; source={}; leaf_rects=[]; total=0; max_depth=0; max_bob=0
    def add(op,*a):
        out.append((op,*a));return len(out)-1
    def visit(g,P,Q,d,b):
        nonlocal total,max_depth,max_bob
        total+=1
        assert P and Q and all(vals[u][g]==1 for u in P) and all(vals[v][g]==0 for v in Q)
        op,*a=nodes[g]
        if op in ('x','neg'):
            max_depth=max(max_depth,d);max_bob=max(max_bob,b)
        if op=='x':
            if a[0] not in source: source[a[0]]=add('x',a[0])
            leaf_rects.append((P,Q,False));return source[a[0]]
        if op=='neg':
            r=add('oracle',len(promises)); promises.append((P,Q)); leaf_rects.append((P,Q,True))
            return r
        assert op in ('and','or'), 'No constant is reached under 1/0 invariant'
        groups=[]
        if op=='or':
            for i,h in enumerate(a):
                pp=frozenset(u for u in P if next(j for j,h2 in enumerate(a) if vals[u][h2]==1)==i)
                if pp: groups.append((h,pp,Q))
        else:
            for i,h in enumerate(a):
                qq=frozenset(v for v in Q if next(j for j,h2 in enumerate(a) if vals[v][h2]==0)==i)
                if qq: groups.append((h,P,qq))
        assert groups
        rr=[visit(h,p,q,d+1,b+(op=='and')) for h,p,q in groups]
        if len(rr)==1: return rr[0]
        return add(op,*rr)
    r=visit(root,U,V,0,0)
    rev=set().union(*(set(product(P,Q)) for P,Q in promises))
    assert sum(len(P)*len(Q) for P,Q in promises)==len(rev)
    assert len(out) <= 2**(max_depth+1)-1, (len(out),max_depth)
    assert len(promises)<=2**max_depth
    assert len(out)<=total
    overlap=max(sum(u in P for P,Q in promises) for u in U)
    assert overlap<=2**max_bob
    for u in U:
        lo=tuple(int(any(p&u==p for p in P)) for P,Q in promises)
        assert evaluate(out,u,lo)[r]==1, ('positive',u)
    for v in V:
        hi=tuple(int(not any(v&q==v for q in Q)) for P,Q in promises)
        assert evaluate(out,v,hi)[r]==0, ('negative',v)
    return out,r,promises,rev,max_depth,max_bob,overlap,total


def dnf(table,n):
    nodes=[('x',i) for i in range(n)]+[('neg',i) for i in range(n)]
    nodes += [('const',0),('const',1)]
    root=2*n
    for x in range(1<<n):
        if table>>x&1:
            r=2*n+1
            for i in range(n):
                nodes.append(('and',r,i if x>>i&1 else n+i));r=len(nodes)-1
            nodes.append(('or',root,r));root=len(nodes)-1
    return nodes,root


def verify_exhaustive():
    count=0; pairs=0; defects=0
    for n in (1,2,3):
        for table in range(1<<(1<<n)):
            nodes,root=dnf(table,n)
            P=[x for x in range(1<<n) if table>>x&1]
            Q=[x for x in range(1<<n) if not (table>>x&1)]
            # Partial restrictions of both sides including incomparable cases.
            for amask in range(1,1<<len(P)):
                for bmask in range(1,1<<len(Q)):
                    U={x for j,x in enumerate(P) if amask>>j&1}
                    V={x for j,x in enumerate(Q) if bmask>>j&1}
                    if any(u&v==u for u,v in product(U,V)): continue
                    result=unfold(nodes,root,U,V)
                    count+=1; pairs+=len(U)*len(V); defects+=len(result[3])
    return count,pairs,defects


def verify_random():
    rng=Random(20261209); cases=0;pairs=0
    for j in range(600):
        n=5
        nodes=[('x',i) for i in range(n)]+[('neg',i) for i in range(n)]
        for z in range(14):nodes.append((rng.choice(['and','or']),rng.randrange(len(nodes)),rng.randrange(len(nodes))))
        root=len(nodes)-1
        layer=[x for x in range(1<<n) if x.bit_count()==2]
        U={x for x in layer if evaluate(nodes,x)[root]}
        V=set(layer)-U
        if U and V:
            t=unfold(nodes,root,U,V)
            cases+=1;pairs+=len(U)*len(V)
    return cases,pairs


def verify_dedicated():
    # A negative literal can be a genuine reached reversed leaf and is replaced by an oracle.
    nodes=[('x',0),('neg',1),('and',0,1),('x',2),('or',2,3)]
    U={0b101,0b100};V={0b010,0b011}
    # choose hard sides compatible with circuit values
    U={u for u in U if evaluate(nodes,u)[-1]}
    V={v for v in V if not evaluate(nodes,v)[-1]}
    assert U and V and not any(u&v==u for u,v in product(U,V))
    result=unfold(nodes,len(nodes)-1,U,V)
    assert result[3]
    # One positive can reach two distinct reversed leaves as Bob changes v.
    nodes2=[('neg',0),('neg',1),('and',0,1),('x',2),('or',2,3)]
    U2={0b100};V2={0b001,0b010}
    many=unfold(nodes2,4,U2,V2)
    assert len(many[2]) == 2 and many[6] == 2 and many[5] == 1
    assert many[3] == set(product(U2,V2))
    return len(result[3]),len(many[3]),many[6]

if __name__=='__main__':
    print('exhaustive', verify_exhaustive())
    print('random',verify_random())
    print('negative',verify_dedicated())
    print('PASS')
