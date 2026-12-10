#!/usr/bin/env python3
"""Finite checks for disjoint-indicator saturation and negative-profile tails.

The asymptotic claims are proved in the note, not inferred from finite tests.
"""
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations, product
from math import comb, factorial
from random import Random

from verify_negative_profiles_and_edge_floor import edges, masks_of_colorings, onto


@lru_cache(None)
def support_mask(n, S):
    return sum(1 << i for i, (a, b) in enumerate(edges(n)) if a in S and b in S)


@lru_cache(None)
def domain(n, k):
    positives = tuple(support_mask(n, frozenset(B)) for B in combinations(range(n), k))
    full, sur = masks_of_colorings(n, k-1)
    return positives, full, sur


def normalize(family):
    fs = {frozenset(S) if len(S) >= 2 else frozenset() for S in family}
    return frozenset(S for S in fs if not any(T < S for T in fs))


def approximate(nodes, root, n, ell, p):
    """Independent small-instance reference sunflower approximator."""
    fams = []
    replacements = 0
    M = (p-1)**ell * factorial(ell)
    for op, *a in nodes:
        if op == 'x':
            family = frozenset((frozenset(edges(n)[a[0]]),))
        elif op == 'c':
            family = frozenset((frozenset(),)) if a[0] else frozenset()
        elif op == 'or':
            family = fams[a[0]] | fams[a[1]]
        elif op == 'and':
            family = frozenset(A | B for A, B in product(fams[a[0]], fams[a[1]])
                               if len(A | B) <= ell)
        else:
            raise ValueError(op)
        family = normalize(family)
        while len(family) > M:
            for flower in combinations(sorted(family, key=lambda S: tuple(sorted(S))), p):
                core = frozenset.intersection(*flower)
                if all(A & B == core for A, B in combinations(flower, 2)):
                    family = normalize((family - set(flower)) | {core})
                    replacements += 1
                    break
            else:
                raise AssertionError('Missing sunflower')
        fams.append(family)
    return fams[root], replacements


def value(nodes, root, x, y=0):
    vals = []
    for op, *a in nodes:
        if op == 'x': v = x >> a[0] & 1
        elif op == 'y': v = y >> a[0] & 1
        elif op == 'c': v = a[0]
        elif op == 'and': v = vals[a[0]] & vals[a[1]]
        elif op == 'or': v = vals[a[0]] | vals[a[1]]
        else: raise ValueError(op)
        vals.append(v)
    return vals[root]


def family_tables(n, k, family):
    U, full, sur = domain(n, k)
    masks = tuple(support_mask(n, S) for S in family)
    return (tuple(any(x & m == m for m in masks) for x in U),
            {w: any(not (w & m) for m in masks) for w in full})


def matching(family):
    chosen = []
    used = set()
    for S in sorted(family, key=lambda S: (len(S), tuple(sorted(S)))):
        assert len(S) >= 2
        if not (S & used):
            chosen.append(S)
            used.update(S)
    assert all(S & used for S in family)
    return chosen, used


def check_family(n, k, ell, family):
    family = normalize(family)
    U, full, sur = domain(n, k)
    pos, neg = family_tables(n, k, family)
    pa = F(sum(pos), len(U))
    rho = F(sum(sur.values()), sum(full.values()))
    nr = F(sum(c for w,c in sur.items() if not neg[w]), sum(sur.values()))
    r = F(comb(ell,2), k-1)
    if frozenset() in family:
        assert pa == 1 and nr == 0
        return pa, nr, rho, r, None
    chosen, used = matching(family)
    m = len(chosen)
    assert pa <= F(k*len(used), n) <= F(k*ell*m,n)
    # Independently count the event that every disjoint selected term fails.
    ms = [support_mask(n, S) for S in chosen]
    q = k-1
    prod = F(1)
    for S in chosen:
        falling = 1
        for i in range(len(S)): falling *= q-i
        prod *= 1-F(falling,q**len(S))
    actual = F(sum(c for w,c in full.items() if all(w & z for z in ms)),
               sum(full.values()))
    assert actual == prod <= min(1,r)**m
    assert nr <= actual/rho
    return pa, nr, rho, r, m


def check_circuit(n,k,ell,p,nodes,root):
    family, replacements = approximate(nodes,root,n,ell,p)
    pa,nr,rho,r,m = check_family(n,k,ell,family)
    U,full,sur = domain(n,k)
    pos,neg = family_tables(n,k,family)
    edge_mask=(1<<comb(n,2))-1
    cp=[value(nodes,root,x) for x in U]
    cn={w:value(nodes,root,edge_mask^w) for w in sur}
    gamma=F(sum(cp),len(U))
    A=F(sum(c and not g for c,g in zip(cp,pos)),len(U))
    B=F(sum(c for w,c in sur.items() if not cn[w] and neg[w]),sum(sur.values()))
    beta=F(sum(c for w,c in sur.items() if not cn[w]),sum(sur.values()))
    assert gamma-A <= pa and beta <= nr+B
    if gamma > A:
        if m is None:
            assert beta <= B
        else:
            lower=F((gamma-A)*n,ell*k).__ceil__()
            assert 1<=lower<=m
            assert beta <= B+min(1,r)**lower/rho
    M=(p-1)**ell*factorial(ell)
    assert A<=len(nodes)*M*M*F(comb(n-ell-1,k-ell-1),comb(n,k))
    assert B<=len(nodes)*M*M*r**p/rho
    return replacements, len(U)+len(sur), int(gamma>A), int(gamma>A and m is not None)


def check_families_and_circuits():
    rng=Random(20261209)
    families=circuits=evaluations=replacements=nonvacuous=nonconstant=0
    for n,k,ell in ((4,3,2),(5,3,2),(6,4,2),(7,4,3),(8,4,2),(8,5,3)):
        terms=[frozenset(S) for j in range(2,ell+1) for S in combinations(range(n),j)]
        if n<=5:
            fs=([S for i,S in enumerate(terms) if mask>>i&1] for mask in range(1<<len(terms)))
        else:
            fs=(rng.sample(terms,rng.randrange(min(len(terms),24)+1)) for _ in range(40))
        for family in fs:
            check_family(n,k,ell,family)
            families+=1
        check_family(n,k,ell,[frozenset()]); families+=1
        for p in (2,3):
            nodes=[('x',i) for i in range(comb(n,2))]+[('c',0),('c',1)]
            # A long OR of distinct input edges exercises actual sunflower replacement.
            for i in range(1,comb(n,2)):
                nodes.append(('or',0 if i==1 else len(nodes)-1,i))
            roots=[0,len(nodes)-1,len(edges(n)),len(edges(n))+1]
            for j in range(60):
                nodes.append((rng.choice(('and','or')),rng.randrange(len(nodes)),rng.randrange(len(nodes))))
                if j%3==0: roots.append(len(nodes)-1)
            for root in roots:
                a,b,c,d=check_circuit(n,k,ell,p,nodes[:root+1],root)
                replacements+=a; evaluations+=b; nonvacuous+=c; nonconstant+=d; circuits+=1
    assert replacements and nonconstant
    print(f'Indicator families: {families}; ordinary DAGs: {circuits}; hard-input evaluations: {evaluations}')
    print(f'Sunflower replacements: {replacements}; gamma>A cases: {nonvacuous}, nonconstant: {nonconstant}')


def check_source_selectors():
    rng = Random(261209)
    cases = fixed_guards = hard_evals = cell_checks = 0
    for n,k,ell in ((5,3,2),(6,3,2),(6,4,3),(7,4,2),(7,5,3)):
        U,full,sur = domain(n,k)
        clique_sets = tuple(combinations(range(n),k))
        edge_ids = {e:i for i,e in enumerate(edges(n))}
        all_edges = (1<<comb(n,2))-1
        rho = F(sum(sur.values()),sum(full.values()))
        gamma = F(1,4)
        r = F(comb(ell,2),k-1)
        b = min(F(1),min(F(1),r)**F(gamma*n,ell*k).__ceil__()/rho)
        for _ in range(6):
            chosen = [frozenset(rng.sample(B,rng.randrange(2,ell+1))) for B in clique_sets]
            terms = tuple(sorted(set(chosen),key=lambda S:(len(S),tuple(sorted(S)))))
            R = len(terms); entire = (1<<R)-1
            K = [1<<terms.index(S) for S in chosen]
            guard_masks = [support_mask(n,S) for S in terms]
            labels = {w:sum(1<<j for j,m in enumerate(guard_masks) if not (w&m)) for w in sur}
            weights = Counter()
            for w,T in labels.items(): weights[T]+=sur[w]
            weights = {T:F(c,sum(sur.values())) for T,c in weights.items()}
            def collision(W):
                return F(sum(bool(W & J) for J in K),len(K))
            nu = sum(q*collision(T) for T,q in weights.items())
            # Build the actual OR of oracle-gated clique indicators.
            nodes = [('x',i) for i in range(len(edge_ids))]+[('y',j) for j in range(R)]
            roots = []
            for j,S in enumerate(terms):
                ids = [edge_ids[e] for e in combinations(sorted(S),2)]
                root = ids[0]
                for x in ids[1:]:
                    nodes.append(('and',root,x)); root=len(nodes)-1
                nodes.append(('and',root,len(edge_ids)+j)); roots.append(len(nodes)-1)
            root=roots[0]
            for x in roots[1:]:
                nodes.append(('or',root,x)); root=len(nodes)-1
            assert all(value(nodes,root,x,J) for x,J in zip(U,K))
            assert all(not value(nodes,root,all_edges^w,entire^T) for w,T in labels.items())
            # The selected singletons are exactly the forced positive oracle sets;
            # each negative's selected set is exactly its accepting guard profile.
            hard_evals+=len(U)+len(sur)
            for T,q in weights.items():
                if collision(T)<=1-gamma:
                    assert q<=b
                cell_checks+=1
            assert sum(q for q in weights.values() if q>b)<=nu/(1-gamma)
            Ws = [0,entire]+list(weights)[:8]
            Ws += [rng.randrange(1<<R) for _ in range(12)]
            for W in Ws:
                family = frozenset(S for j,S in enumerate(terms) if not (W>>j&1))
                pa,nr,_,_,_ = check_family(n,k,ell,family)
                pa2=F(sum(value(nodes,root,x,entire^W) for x in U),len(U))
                nr2=F(sum(c for w,c in sur.items() if not value(nodes,root,all_edges^w,entire^W)),sum(sur.values()))
                assert (pa,nr)==(pa2,nr2)
                assert pa>=1-collision(W)
                covered=sum(q for T,q in weights.items() if T&W==T)
                assert nr>=covered
                if 1-collision(W)>=gamma:
                    assert covered<=nr<=b
                hard_evals+=len(U)+len(sur)
                fixed_guards+=1
            cases+=1
    print(f'Source robust CLOs: {cases}; fixed guards: {fixed_guards}; label checks: {cell_checks}; hard-input evaluations: {hard_evals}')


def check_profile_counting():
    # Independent finite probability lemma, using exact rational masses.
    # A cell with mass > b must collide with >1-gamma of positives.
    rng=Random(9)
    cases=0
    for _ in range(1500):
        weights=[rng.randrange(1,20) for _ in range(rng.randrange(2,14))]
        q=[F(w,sum(weights)) for w in weights]
        a=[F(rng.randrange(17),16) for _ in q]
        gamma=F(rng.randrange(1,9),16)
        b=max((w for w,x in zip(q,a) if x<=1-gamma),default=F(0))
        nu=sum(w*x for w,x in zip(q,a))
        assert sum(w for w in q if w>b)<=nu/(1-gamma)
        for m in range(len(q)+1):
            # Largest m cells maximize the mass of an m-label collection.
            assert sum(sorted(q,reverse=True)[:m])<=m*b+nu/(1-gamma)
            cases+=1
    # Verify the bounded-cardinality subset count independently.
    for R in range(15):
        for d in range(R+2):
            actual=sum(comb(R,j) for j in range(min(R,d)+1))
            assert actual<=(R+1)**d
            cases+=1
    print(f'Negative-profile mass and subset-count inequalities: {cases}')


def check_parameter_arithmetic():
    # For dyadic n=2^u, verify the sufficient explicit-regime inequalities
    # with integers, without materializing a giant coloring domain or 2^p.
    cases=0
    for u in (256,272,320,512,1024):
        n=1<<u
        for ell in (2,3,8,1<<(u//8)):
            assert ell*ell<=1<<(u//4)
            assert 11*ell*u<=8*(1<<(3*u//16))  # B's prefactor <=2^(p/2), p=n^(3/16)
            assert (1<<(3*u//4))>=2*ell*ell*(1<<(u//4))  # sufficient scale for the matching bound
            assert (1<<(3*u//8))//2>=1<<(3*u//16)
            cases+=1
    # Fixed polynomial sizes: choose xi=1/3, ell=24(a+1).
    # Check sufficient log2 arithmetic for the asymptotic parameter choice.
    for a in (1,2,5,10):
        ell=24*(a+1)
        for u in (300,600,1200):
            p=1<<(u//3)
            assert F(ell,12)>a+1
            assert 2*factorial(ell).bit_length()+F(a- F(ell,12)-F(3,4))*u <= -F(u,4)-1
            assert 2*factorial(ell).bit_length()+(a+F(2*ell,3))*u <= p//2
            assert (1<<(u//2))>=2*ell*p
            cases+=1
    print(f'Large-parameter sufficient arithmetic: {cases} cases')


if __name__=='__main__':
    check_families_and_circuits()
    check_source_selectors()
    check_profile_counting()
    check_parameter_arithmetic()
    print('PASS: negative rejection saturation and profile concentration')
