#!/usr/bin/env python3
"""Finite frontier abstraction, certificate branching, and profile compatibility checks."""
from fractions import Fraction as F
from itertools import combinations, product
from math import comb
from random import Random


def values(nodes, x, y):
    out = []
    for op, *a in nodes:
        if op == 'x': z = (x >> a[0]) & 1
        elif op == 'y': z = (y >> a[0]) & 1
        elif op == 'c': z = a[0]
        elif op == 'and': z = out[a[0]] & out[a[1]]
        elif op == 'or': z = out[a[0]] | out[a[1]]
        else: raise ValueError(op)
        out.append(z)
    return out


def extremal(x, promises, positive):
    if positive:
        return sum(1 << j for j, (P,Q) in enumerate(promises) if x in P)
    return sum(1 << j for j, (P,Q) in enumerate(promises) if x not in Q)


def relation(promises):
    return set().union(*(set(product(P,Q)) for P,Q in promises))


def check_robust(nodes, root, U, V, promises):
    assert U and V and all(u & v != u for u,v in product(U,V))
    assert all(P <= U and Q <= V for P,Q in promises)
    assert all(values(nodes,u,extremal(u,promises,True))[root] for u in U)
    assert all(not values(nodes,v,extremal(v,promises,False))[root] for v in V)


def dependencies(nodes):
    xs, ys = [], []
    for op,*a in nodes:
        if op == 'x': X,Y = {a[0]},set()
        elif op == 'y': X,Y = set(),{a[0]}
        elif op == 'c': X,Y = set(),set()
        else: X,Y = xs[a[0]]|xs[a[1]],ys[a[0]]|ys[a[1]]
        xs.append(X); ys.append(Y)
    return xs,ys


def reachable(nodes, root):
    seen = set()
    def rec(g):
        if g in seen: return
        seen.add(g)
        if nodes[g][0] in ('and','or'):
            for h in nodes[g][1:]: rec(h)
    rec(root)
    return seen


def pure_frontier(nodes, root):
    xs,ys = dependencies(nodes)
    reach = reachable(nodes,root)
    pure = {g for g in reach if ys[g] and not xs[g]}
    return ({root} if root in pure else set()) | {
        h for g in reach if g not in pure and nodes[g][0] in ('and','or')
        for h in nodes[g][1:] if h in pure}


def abstract(nodes, root, U, V, promises, cut):
    check_robust(nodes,root,U,V,promises)
    low = {u:values(nodes,u,extremal(u,promises,True)) for u in U}
    high = {v:values(nodes,v,extremal(v,promises,False)) for v in V}
    xs,_ = dependencies(nodes)
    out,ps,done,old_ids,active = [],[],{},{},set()
    def add(op,*args):
        out.append((op,*args)); return len(out)-1
    def visit(g):
        if g in done: return done[g]
        op,*a = nodes[g]
        if g in cut:
            active.add(g)
            j = len(ps)
            ps.append(({u for u in U if low[u][g]}, {v for v in V if not high[v][g]}))
            r = add('y',j)
        elif op == 'y':
            if a[0] not in old_ids:
                old_ids[a[0]] = len(ps); ps.append(promises[a[0]])
            r = add('y',old_ids[a[0]])
        elif op in ('and','or'):
            r = add(op,visit(a[0]),visit(a[1]))
        else: r = add(op,*a)
        done[g] = r
        return r
    r = visit(root)
    check_robust(out,r,U,V,ps)
    assert len(out) <= len(nodes)
    assert len(ps) == len(active)+len(old_ids)
    old,new = relation(promises),relation(ps)
    S = set().union(*(xs[g] for g in active))
    witnesses = {(u,v) for u,v in product(U,V) if any(u>>i&1 and not(v>>i&1) for i in S)}
    assert new <= old | witnesses
    assert len(new-old) <= len(witnesses-old)
    # Verify the comparison at every retained gate, not only the root.
    for u in U:
        tab = values(out,u,extremal(u,ps,True))
        assert all(tab[h]>=low[u][g] for g,h in done.items())
    for v in V:
        tab = values(out,v,extremal(v,ps,False))
        assert all(tab[h]<=high[v][g] for g,h in done.items())
    return out,r,ps,old,new,S,active,old_ids


def certificate_checks(nodes, root, U, V, ps):
    _,ys = dependencies(nodes)
    reach = reachable(nodes,root)
    tested = 0
    for positive, points in ((True,U),(False,V)):
        select_op, branch_op = ('or','and') if positive else ('and','or')
        choice_count = sum(nodes[g][0]==select_op and bool(ys[g]) for g in reach)
        branch_count = sum(nodes[g][0]==branch_op and all(ys[h] for h in nodes[g][1:]) for g in reach)
        labels = set()
        for x in points:
            extreme = extremal(x,ps,positive)
            tab = values(nodes,x,extreme)
            want = int(positive)
            chosen, seen, branch_seen = set(),set(),set()
            def visit(g):
                if g in seen or not ys[g]: return
                seen.add(g)
                assert tab[g] == want
                op,*a = nodes[g]
                if op == 'y': chosen.add(a[0]); return
                if op == select_op:
                    visit(next(h for h in a if tab[h]==want))
                else:
                    assert op == branch_op
                    if all(ys[h] for h in a): branch_seen.add(g)
                    for h in a: visit(h)
            visit(root)
            bits = sum(1<<j for j in chosen)
            assert len(chosen)<=len(branch_seen)+1<=branch_count+1
            assert bits & (~extreme if positive else extreme) == 0
            fixed = bits if positive else ((1<<len(ps))-1)^bits
            assert values(nodes,x,fixed)[root] == want
            labels.add(frozenset(chosen)); tested+=1
        assert len(labels)<=2**choice_count
    return tested


def fixture(rng):
    width=5
    layer=[sum(1<<i for i in B) for B in combinations(range(width),2)]
    rng.shuffle(layer)
    U,V=set(layer[:4]),set(layer[4:8])
    R=rng.randrange(3,9)
    nodes=[('x',i) for i in range(width)]+[('y',j) for j in range(R)]
    pools=list(range(width,width+R))
    for _ in range(10):
        a,b=rng.choices(pools,k=2)
        nodes.append((rng.choice(('and','or')),a,b)); pools.append(len(nodes)-1)
    _,ys=dependencies(nodes)
    P=[set() for _ in range(R)]; Q=[set() for _ in range(R)]
    terms=[]
    for u in sorted(U):
        bit=rng.choice([i for i in range(width) if u>>i&1])
        g=rng.choice(pools)
        for j in ys[g]:
            P[j].add(u); Q[j].update(v for v in V if v>>bit&1)
        nodes.append(('and',bit,g)); terms.append(len(nodes)-1)
    root=terms[0]
    for g in terms[1:]:
        nodes.append(('or',root,g)); root=len(nodes)-1
    # A shared absorption wrapper adds redundant mixed structure.
    nodes.append(('and',rng.choice(pools),root)); h=len(nodes)-1
    nodes.append(('or',root,h)); root=len(nodes)-1
    return nodes,root,U,V,list(zip(P,Q))


def verify_frontiers():
    rng=Random(20261209)
    cases=certs=full_cuts=pure_cuts=strict_spill=strict_shrink=0
    for _ in range(200):
        nodes,root,U,V,ps=fixture(rng)
        reach=reachable(nodes,root)
        Y={g for g in reach if nodes[g][0]=='y'}
        F0=pure_frontier(nodes,root)
        cuts=[set(),{root},Y,F0,set(rng.sample(sorted(reach),3)),Y|set(rng.sample(sorted(reach),5))]
        for cut in cuts:
            out,r,qq,old,new,S,active,oldids=abstract(nodes,root,U,V,ps,cut)
            certs+=certificate_checks(out,r,U,V,qq)
            if not oldids:
                assert len(qq)<=len(cut); full_cuts+=1
            if cut==F0:
                assert not S and not oldids and new<=old
                X,Y2=dependencies(out)
                assert all(X[g] for g in reachable(out,r) if Y2[g] and out[g][0] in ('and','or'))
                pure_cuts+=1
            strict_spill+=bool(new-old)
            strict_shrink+=len(qq)<len(ps)
            cases+=1
    # Attain the graph-witness spill bound exactly on a non-root cut.
    nodes=[('x',0),('c',1),('and',0,1),('y',0),('or',2,3)]
    out,r,ps,old,new,S,active,oldids=abstract(nodes,4,{1,2},{4},[({2},{4})],{2})
    assert S=={0} and len(old)==1 and len(new)==2 and new-old=={(1,4)}
    print(f'Frontier abstraction: {cases} cuts, {full_cuts} complete cuts, {pure_cuts} pure frontiers, {strict_spill} locality expansions, {strict_shrink} reduced oracle counts')
    print(f'Certificate branching: {certs} hard-input certificates; exact spill equality fixture passed')


def choose(n,k):
    return comb(n,k) if 0<=k<=n else 0


def verify_uniform_profiles():
    checks=0
    for R,a,b in ((6,1,2),(9,2,3),(12,3,4),(64,2,2),(384,2,3),(1024,4,4),(4096,8,8)):
        collision=1-F(choose(R-a,b),comb(R,b))
        assert collision<=F(a*b,R)
        for t in range(R+1):
            alpha=F(choose(t,a),comb(R,a)); beta=F(choose(R-t,b),comb(R,b))
            assert alpha<=F(t,R)**a and beta<=F(R-t,R)**b
            if R<=12:
                Ks=list(combinations(range(R),a)); Zs=list(combinations(range(R),b))
                assert alpha==F(sum(all(i<t for i in K) for K in Ks),len(Ks))
                assert beta==F(sum(all(i>=t for i in Z) for Z in Zs),len(Zs))
            checks+=1
    print(f'Uniform support laws: {checks} exact cardinality/cut checks')


def source(n,k):
    es=tuple(combinations(range(n),2))
    U={sum(1<<i for i,(a,b) in enumerate(es) if a in B and b in B) for B in combinations(range(n),k)}
    V={sum(1<<i for i,(a,b) in enumerate(es) if chi[a]!=chi[b]) for chi in product(range(k-1),repeat=n) if len(set(chi))==k-1}
    assert all(u&v not in (u,v) for u,v in product(U,V))
    return sorted(U),sorted(V),len(es)


def explicit_extension(U,V,N,K,Z,R):
    # On the union antichain this realizes AND(K(u)) on positives and
    # OR(Z(v)) on negatives. The outer DAG is intentionally unrestricted in size.
    nodes=[('x',i) for i in range(N)]+[('y',j) for j in range(R)]
    nodes += [('c',0),('c',1)]
    zero,one=N+R,N+R+1
    def fold(op,ids,default):
        if not ids: return default
        root=ids[0]
        for h in ids[1:]: nodes.append((op,root,h)); root=len(nodes)-1
        return root
    terms=[]
    for positive,points,labels in ((True,U,K),(False,V,Z)):
        for x,T in zip(points,labels):
            guard=fold('and',[i for i in range(N) if x>>i&1],one)
            term=fold('and' if positive else 'or',[N+j for j in sorted(T)],one if positive else zero)
            nodes.append(('and',guard,term)); terms.append(len(nodes)-1)
    return nodes,fold('or',terms,zero)


def verify_extensions():
    rng=Random(271828)
    cases=points=assignments=cuts=0
    for n,k in ((5,3),(6,3),(7,4)):
        U,V,N=source(n,k)
        for R in (5,7):
            for _ in range(2):
                K=[set(rng.sample(range(R),rng.randrange(1,R+1))) for u in U]
                Z=[set(rng.sample(range(R),rng.randrange(1,R+1))) for v in V]
                nodes,root=explicit_extension(U,V,N,K,Z,R)
                ps=[({u for u,T in zip(U,K) if j in T},{v for v,T in zip(V,Z) if j in T}) for j in range(R)]
                # A bitset of all 2^R oracle assignments validates the actual
                # shared circuit on every hard input and every oracle vector.
                all_y=(1<<(1<<R))-1
                ycols=[sum(1<<y for y in range(1<<R) if y>>j&1) for j in range(R)]
                actual={}
                for positive,side,labels in ((True,U,K),(False,V,Z)):
                    for x,T in zip(side,labels):
                        tab=[]
                        for op,*a in nodes:
                            if op=='x': z=all_y if x>>a[0]&1 else 0
                            elif op=='y': z=ycols[a[0]]
                            elif op=='c': z=all_y if a[0] else 0
                            elif op=='and': z=tab[a[0]]&tab[a[1]]
                            else: z=tab[a[0]]|tab[a[1]]
                            tab.append(z)
                        expected=sum(1<<y for y in range(1<<R) if (all(y>>j&1 for j in T) if positive else any(y>>j&1 for j in T)))
                        assert tab[root]==expected
                        actual[x]=tab[root]
                        points+=1; assignments+=1<<R
                for u,T in zip(U,K):
                    assert actual[u]>>extremal(u,ps,True)&1
                for v,T in zip(V,Z):
                    assert not(actual[v]>>extremal(v,ps,False)&1)
                assert relation(ps)=={(u,v) for u,A in zip(U,K) for v,B in zip(V,Z) if A&B}
                for y in range(1<<R):
                    A={j for j in range(R) if y>>j&1}
                    assert sum(actual[u]>>y&1 for u in U)==sum(T<=A for T in K)
                    assert sum(not(actual[v]>>y&1) for v in V)==sum(not(T&A) for T in Z)
                    cuts+=1
                cases+=1
    print(f'Source profile extensions: {cases} actual DAGs, {points} hard inputs, {assignments} oracle-vector evaluations, {cuts} constant-fixing cuts')


if __name__=='__main__':
    verify_frontiers()
    verify_uniform_profiles()
    verify_extensions()
    print('PASS: frontier abstraction, branching certificates and profile compatibility')
