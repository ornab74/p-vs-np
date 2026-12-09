#!/usr/bin/env python3
"""Finite checks for matching-prefix reachability and local rectangle glue."""
from fractions import Fraction
from itertools import combinations, product
from math import comb
from random import Random


def subsets(m, t):
    return [sum(1 << i for i in S) for j in range(min(m, t)+1)
            for S in combinations(range(m), j)]


def check_prefix(n, k, m):
    assert k >= 3 and 2*m+k <= n and m >= 1
    q, t = k-1, k//2
    prefix = tuple((2*i, 2*i+1) for i in range(m))
    patterns = subsets(m, t)
    # Canonical pure cliques with all possible matching-edge patterns.
    positives = {}
    for S in patterns:
        B = {v for i, e in enumerate(prefix) if S >> i & 1 for v in e}
        B.update(range(2*m, 2*m+k-len(B)))
        assert len(B) == k
        assert sum(1 << i for i, (a,b) in enumerate(prefix) if a in B and b in B) == S
        positives[S] = B
    # Canonical onto colorings realizing all matching-edge patterns.
    negatives = {}
    for T in range(1 << m):
        chi = [0]*n
        for i, (a,b) in enumerate(prefix):
            chi[b] = (T >> i) & 1
        for j in range(q):
            chi[2*m+j] = j
        assert set(chi) == set(range(q))
        assert sum(1 << i for i, (a,b) in enumerate(prefix) if chi[a] != chi[b]) == T
        negatives[T] = chi
    matrix = {}
    for S, T in product(patterns, negatives):
        B, chi = positives[S], negatives[T]
        # Simulate the scan until this prefix ends.
        reached = all(not (a in B and b in B and chi[a] == chi[b]) for a,b in prefix)
        assert reached == (S & T == S)
        matrix[S,T] = reached
    A = sum(comb(m,j) for j in range(min(m,t)+1))
    assert len({tuple(matrix[S,T] for T in negatives) for S in patterns}) == A
    assert len({tuple(matrix[S,T] for S in patterns) for T in negatives}) == 1 << m
    # Diagonal on all patterns, with at least one cross entry false.
    for S,T in product(patterns, repeat=2):
        assert matrix[S,S]
        if S != T:
            assert not (matrix[S,T] and matrix[T,S])
    # Exact row cover and unit triangular submatrix ordered by cardinality.
    ordered = sorted(patterns, key=lambda S: (S.bit_count(), S))
    for i, S in enumerate(ordered):
        assert matrix[S,S]
        for T in ordered[:i]:
            assert not matrix[S,T]
    return A, len(negatives), len(matrix)


def check_mass(n,k,m):
    q = k-1
    Bsets = list(map(set, combinations(range(n), k)))
    colors = [chi for chi in product(range(q), repeat=n) if len(set(chi)) == q]
    prefix = tuple((2*i, 2*i+1) for i in range(m))
    p = Fraction(sum(chi[0] == chi[1] for chi in colors), len(colors))
    assert p <= Fraction(1,q)
    U_patterns = [sum(1<<i for i,(a,b) in enumerate(prefix) if a in B and b in B) for B in Bsets]
    V_patterns = [sum(1<<i for i,(a,b) in enumerate(prefix) if chi[a] != chi[b]) for chi in colors]
    excess = Fraction(sum(S & T != S for S,T in product(U_patterns,V_patterns)),len(Bsets)*len(colors))
    exact_union_bound = m*Fraction(k*(k-1),n*(n-1))*p
    assert excess <= exact_union_bound <= Fraction(m*k,n*(n-1))
    return excess, len(Bsets)*len(colors)


def check_glue():
    # For every two-by-two rectangle-cover incidence system with 3 labels,
    # compare the explicit DNF and all pointwise admissible leaf assignments.
    covers = assignments = 0
    for P0,P1,Q0,Q1 in product(range(8),repeat=4):
        P, Q = (P0,P1),(Q0,Q1)
        if not all(a & b for a,b in product(P,Q)):
            continue
        # DNF whose terms are the positive membership profiles.
        def glue(z):
            return int(any(a & z == a for a in P))
        for a in P:
            for z in range(8):
                if a & z == a:
                    assert glue(z) == 1
                    assignments += 1
        for b in Q:
            for z in range(8):
                if b & z == 0:
                    assert glue(z) == 0
                    assignments += 1
        covers += 1
    return covers, assignments


def evaluate(nodes,x,y=()):
    vals = []
    for op,*a in nodes:
        if op == 'x':
            v = x >> a[0] & 1
        elif op == 'neg':
            v = 1-(x >> a[0] & 1)
        elif op == 'oracle':
            v = y[a[0]]
        elif op == 'and':
            v = vals[a[0]] & vals[a[1]]
        elif op == 'or':
            v = vals[a[0]] | vals[a[1]]
        else:
            raise ValueError(op)
        vals.append(v)
    return vals


def compile_cover(nodes,root,U,V,mode):
    tab = {x:evaluate(nodes,x) for x in U|V}
    reached = [set() for _ in nodes]
    rev = set()
    def branch(g,x,bit):
        return next(b for b,h in enumerate(nodes[g][1:]) if tab[x][h] == bit)
    for u,v in product(U,V):
        g = root
        while True:
            assert tab[u][g] and not tab[v][g]
            reached[g].add((u,v))
            op,*a = nodes[g]
            if op in ('x','neg'):
                if op == 'neg':
                    rev.add((u,v))
                break
            b = branch(g,u,1) if op == 'or' else branch(g,v,0)
            g = a[b]
    covers = []
    for g,E in enumerate(reached):
        if g == root:
            rs = [(U,V)]
        elif mode == 'feasible':
            P,Q = {u for u in U if tab[u][g]},{v for v in V if not tab[v][g]}
            rs = [(P,Q)] if P and Q else []
        elif mode == 'rows':
            rs = [({u},{v for w,v in E if w==u}) for u in {u for u,v in E}]
        elif mode == 'columns':
            rs = [({u for u,w in E if w==v},{v}) for v in {v for u,v in E}]
        elif mode == 'pairs':
            rs = [({u},{v}) for u,v in sorted(E)]
        else:
            raise ValueError(mode)
        assert all(P and Q and all(tab[u][g] and not tab[v][g] for u,v in product(P,Q)) for P,Q in rs)
        if mode != 'feasible':
            assert set().union(*(set(product(P,Q)) for P,Q in rs)) == E
        covers.append(rs)
    built, promises, states = [], [], {}
    def add(op,*a):
        built.append((op,*a))
        return len(built)-1
    def fold(op,items):
        items=list(dict.fromkeys(items))
        assert items
        r=items[0]
        for a in items[1:]:
            r=add(op,r,a)
        return r
    def glue(h,P,Q):
        rs=covers[h]
        profiles=set()
        for u in P:
            J=[j for j,(A,B) in enumerate(rs) if u in A]
            for z in range(1,len(J)+1):
                valid=next((K for K in combinations(J,z) if all(any(v in rs[j][1] for j in K) for v in Q)),None)
                if valid is not None:
                    profiles.add(valid)
                    break
            else:
                raise AssertionError('routed rectangle not covered')
        return fold('or',[fold('and',[states[h,j] for j in K]) for K in sorted(profiles)])
    for g,(op,*a) in enumerate(nodes):
        for j,(P,Q) in enumerate(covers[g]):
            if op == 'x':
                out=add('x',a[0])
            elif op == 'neg':
                out=add('oracle',len(promises))
                promises.append((P,Q))
            else:
                children=[]
                for b,h in enumerate(a):
                    P_b={u for u in P if branch(g,u,1)==b} if op=='or' else P
                    Q_b={v for v in Q if branch(g,v,0)==b} if op=='and' else Q
                    if P_b and Q_b:
                        children.append(glue(h,P_b,Q_b))
                out=fold(op,children)
            states[g,j]=out
    union=set().union(*(set(product(P,Q)) for P,Q in promises))
    assert rev <= union
    if mode != 'feasible':
        assert union==rev
    r=states[root,0]
    for u in U:
        lo=tuple(int(any(p&u==p for p in P)) for P,Q in promises)
        assert evaluate(built,u,lo)[r]==1
    for v in V:
        hi=tuple(int(not any(v&q==v for q in Q)) for P,Q in promises)
        assert evaluate(built,v,hi)[r]==0
    return len(rev),len(union)


def check_routing():
    rng=Random(1209)
    count=strict=0
    for _ in range(400):
        width=4
        nodes=[('x',i) for i in range(width)]+[('neg',i) for i in range(width)]
        for j in range(12):
            nodes.append((rng.choice(('and','or')),rng.randrange(len(nodes)),rng.randrange(len(nodes))))
        root=len(nodes)-1
        layer={x for x in range(1<<width) if x.bit_count()==2}
        U={x for x in layer if evaluate(nodes,x)[root]}
        V=layer-U
        if not U or not V:
            continue
        for mode in ('rows','columns','pairs','feasible'):
            a,b=compile_cover(nodes,root,U,V,mode)
            count+=1
            strict+=b>a
    return count,strict


if __name__ == '__main__':
    cases = comparisons = 0
    for k in range(3,11):
        for m in range(1,8):
            A,M,pairs = check_prefix(2*m+k,k,m)
            comparisons += pairs
            cases += 1
    print(f'Matching prefix: {cases} domains, {comparisons} canonical hard pairs')
    mass_pairs = 0
    for n,k,m in ((5,3,1),(6,3,1),(7,3,2),(6,4,1),(8,4,2)):
        mass,pairs = check_mass(n,k,m)
        mass_pairs += pairs
        print(f'Onto mass n={n}, k={k}, m={m}: excess={mass}, bound={Fraction(m*k,n*(n-1))}')
    print(f'Mass: {mass_pairs} positive/coloring pairs')
    c,a = check_glue()
    print(f'Glue: {c} covering incidence systems, {a} admissible pointwise evaluations')
    r,b = check_routing()
    print(f'Routing: {r} actual compiled DAGs, {b} strict feasible-cover locality expansions')
    print('PASS: exact matching-prefix complexity, approximate mass, and incidence glue')
