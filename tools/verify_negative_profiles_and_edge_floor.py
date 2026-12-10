#!/usr/bin/env python3
"""Finite checks of the negative-profile sampling lemma and graph-read floor.

The asymptotic statements follow from the accompanying proofs, not these tests.
"""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations, product
from math import comb, exp, isqrt, sqrt
from random import Random


def weight_vector(weights):
    total = sum(weights)
    return tuple(F(w, total) for w in weights)


def sampler(labels, weights, theta):
    """Exact law of weighted sampling without replacement, stopped at mass > theta."""
    m = len(labels)
    assert m and sum(weights[j] for j in labels) >= F(1, 2)
    heavy = tuple(j for j in labels if weights[j] >= F(1, 8*m))
    assert sum(weights[j] for j in heavy) >= F(3, 8)
    bound = (8*m*theta).__floor__() + 1
    out = []

    def rec(remaining, selected, mass, prob):
        if mass > theta:
            assert len(selected) <= bound
            out.append((selected, prob))
            return
        rem_mass = sum(weights[j] for j in remaining)
        assert rem_mass >= F(1, 4)
        for j in remaining:
            rec(tuple(i for i in remaining if i != j), selected+(j,),
                mass+weights[j], prob*weights[j]/rem_mass)

    rec(heavy, (), F(0), F(1))
    assert sum(p for _, p in out) == 1
    return out, bound


def guarded_circuit(K, Z, R):
    """An actual robust circuit on distinct one-hot hard inputs.

    At u_i it computes AND(K_i); at v_j it computes OR(Z_j).
    Empty AND and OR are constants 1 and 0 respectively.
    """
    nodes = [('x', i) for i in range(len(K)+len(Z))]
    offset = len(nodes)
    nodes += [('y', j) for j in range(R)]
    nodes += [('c', 0), ('c', 1)]
    zero, one = len(nodes)-2, len(nodes)-1

    def fold(op, ids, default):
        if not ids:
            return default
        root = ids[0]
        for i in ids[1:]:
            nodes.append((op, root, i))
            root = len(nodes)-1
        return root

    terms = []
    for i, S in enumerate(K+Z):
        positive = i < len(K)
        term = fold('and' if positive else 'or',
                    [offset+j for j in sorted(S)], one if positive else zero)
        nodes.append(('and', i, term))
        terms.append(len(nodes)-1)
    root = fold('or', terms, zero)
    return nodes, root


def evaluate(nodes, root, x, y):
    vals = []
    for op, *a in nodes:
        if op == 'x':
            v = x >> a[0] & 1
        elif op == 'y':
            v = y >> a[0] & 1
        elif op == 'c':
            v = a[0]
        elif op == 'and':
            v = vals[a[0]] & vals[a[1]]
        elif op == 'or':
            v = vals[a[0]] | vals[a[1]]
        else:
            raise ValueError(op)
        vals.append(v)
    return vals[root]


def bits(S):
    return sum(1 << j for j in S)


def sampling_case(K, Z, p, q, labels, theta, R):
    assert len(set(Z)) == len(Z)  # already grouped by rejecting-support label
    assert sum(p) == sum(q) == 1
    assert 0 <= theta <= F(1, 8)
    collision = tuple(sum(q[j] for j, T in enumerate(Z) if S & T) for S in K)
    nu = sum(p[i]*delta for i, delta in enumerate(collision))
    if nu > F(1, 16):
        return None
    typical = [i for i, delta in enumerate(collision) if delta <= F(1, 8)]
    assert sum(p[i] for i in typical) >= F(1, 2)
    law, h = sampler(labels, q, theta)
    nodes, root = guarded_circuit(K, Z, R)
    full = (1 << R)-1
    # Check extrema of the explicitly selected oracle promises.
    assert all(evaluate(nodes, root, 1 << i, bits(S)) for i, S in enumerate(K))
    assert all(not evaluate(nodes, root, 1 << (len(K)+j), full ^ bits(T))
               for j, T in enumerate(Z))
    # Independently compute each ordinary fixed guard's actual truth table.
    gs = []
    for j, T in enumerate(Z):
        y = full ^ bits(T)
        gs.append(tuple(evaluate(nodes, root, 1 << i, y)
                        for i in range(len(K)+len(Z))))
        assert not gs[j][len(K)+j]
        assert all(gs[j][i] for i, S in enumerate(K) if not S & T)
    good = [F(0) for _ in K]
    expected_accept = F(0)
    multi = 0
    for selected, prob in law:
        assert sum(q[j] for j in selected) > theta
        assert len(selected) <= h
        multi += len(selected) > 1
        accept = [all(gs[j][i] for j in selected) for i in range(len(K))]
        reject_mass = sum(q[i] for i in range(len(Z))
                          if not all(gs[j][len(K)+i] for j in selected))
        assert reject_mass > theta
        expected_accept += prob * sum(w for w, ok in zip(p, accept) if ok)
        for i, S in enumerate(K):
            if all(not S & Z[j] for j in selected):
                good[i] += prob
                assert accept[i]
    assert all(good[i] >= F(1, 2**h) for i in typical)
    assert expected_accept >= F(1, 2**(h+1))
    return len(law), multi, len(nodes), len(typical), nu


def check_sampling():
    rng = Random(20261209)
    cases = paths = multi = strict = partial = 0
    for trial in range(240):
        R = 8
        m = rng.choice((4, 6, 8, 12, 16))
        # Negative labels use only first four oracle indices.
        codes = rng.sample(range(16), m)
        Z = tuple(frozenset(j for j in range(4) if z >> j & 1) for z in codes)
        q = weight_vector([rng.randrange(1, 21) for _ in Z])
        # The large positive cells have disjoint supports; the rare one may collide.
        K = (frozenset((4,)), frozenset((5, 6)),
             frozenset(j for j in range(R) if rng.randrange(3)==0))
        p = (F(1, 2), F(15, 32), F(1, 32))
        # Include diverse nontrivial collisions on a substantial positive mass
        # if the chosen negative marginal of the added oracle is sufficiently low.
        j = min(range(4), key=lambda b:sum(w for T, w in zip(Z, q) if b in T))
        if sum(w for T,w in zip(Z,q) if j in T) <= F(1, 16):
            K = (frozenset((4,j)), K[1], K[2])
        selected = tuple(range(m))
        other = tuple(sorted(rng.sample(range(m), rng.randrange(1,m+1))))
        collections = [selected]
        if sum(q[j] for j in other) >= F(1, 2) and other != selected:
            collections.append(other)
            partial += 1
        for labels in collections:
            for theta in (F(0), F(1, 16), F(1, 8)):
                ans = sampling_case(K, Z, p, q, labels, theta, R)
                if ans is None:
                    continue
                paths += ans[0]
                multi += ans[1]
                strict += ans[-1] > 0
                cases += 1
    # A deliberately skewed collection forces the rare labels to be discarded.
    Z = tuple(frozenset(j for j in range(4) if i >> j & 1) for i in range(16))
    K = (frozenset((4,)), frozenset((0,)))
    q = weight_vector([1]*8+[100]*8)
    p = (F(31,32), F(1,32))
    for theta in (F(1,16), F(1,8)):
        ans = sampling_case(K,Z,p,q,tuple(range(16)),theta,8)
        assert ans is not None
        paths += ans[0]; multi += ans[1]; strict += ans[-1] > 0; cases += 1
    assert cases and multi and strict and partial
    print(f'Negative-profile sampling: {cases} actual robust DAG cases, '
          f'{paths} exact stopped sampling transcripts, {multi} multi-step transcripts, '
          f'{strict} positive-locality cases; {partial} partial collections')


def edges(n):
    return tuple(combinations(range(n),2))


def onto(n,q):
    return sum((-1)**i*comb(q,i)*(q-i)**n for i in range(q+1))


def masks_of_colorings(n,q):
    es = edges(n)
    all_masks, on_masks = Counter(), Counter()
    for chi in product(range(q),repeat=n):
        mask = sum(1<<i for i,(a,b) in enumerate(es) if chi[a]==chi[b])
        all_masks[mask] += 1
        if len(set(chi)) == q:
            on_masks[mask] += 1
    assert sum(all_masks.values()) == q**n
    assert sum(on_masks.values()) == onto(n,q)
    return all_masks, on_masks


def degeneracy_counts(k,H):
    es = edges(k)
    adj = [set() for _ in range(k)]
    for i,(a,b) in enumerate(es):
        if H>>i&1:
            adj[a].add(b); adj[b].add(a)
    remaining = set(range(k))
    d = []
    while remaining:
        v = min(remaining,key=lambda u:(len(adj[u]&remaining),u))
        d.append(len(adj[v]&remaining))
        remaining.remove(v)
    assert sum(d)==H.bit_count()
    assert max(d,default=0)<=isqrt(2*H.bit_count())
    return tuple(d)


def check_proper_coloring():
    tested = analytic = 0
    for k in range(3,7):
        q=k-1;N=comb(k,2)
        masks,_=masks_of_colorings(k,q)
        total=q**k
        mean=sum(F(c*w.bit_count(),total) for w,c in masks.items())
        variance=sum(F(c,total)*(w.bit_count()-mean)**2 for w,c in masks.items())
        assert mean == F(k,2)
        assert variance == F(N,q)*(1-F(1,q))
        for H in range(1<<N):
            d=degeneracy_counts(k,H)
            if max(d)>=q:
                continue
            actual=F(sum(c for w,c in masks.items() if not w&H),total)
            bound=F(1)
            for dd in d:
                bound*=1-F(dd,q)
            assert actual>=bound
            tested+=1
            if 2*max(d)<=q:
                # The exact rational greedy test above is primary. This also
                # checks the analytic exponential bound in small cases.
                val=exp(-H.bit_count()/q-H.bit_count()*max(d)/(q*q))
                assert float(actual)+1e-12>=val
                analytic+=1
    print(f'Coloring and degeneracy: {tested} exact graph/q cases, '
          f'{analytic} exponential-bound checks; collision means/variances for k=3..6')


def witness_distribution(n,k,masks):
    es=edges(n)
    counts=Counter()
    for B in combinations(range(n),k):
        B=set(B)
        P=sum(1<<i for i,(a,b) in enumerate(es) if a in B and b in B)
        for mask,weight in masks.items():
            counts[P&mask]+=weight
    return counts


def mass(counts,S):
    return F(sum(c for w,c in counts.items() if not w&S),sum(counts.values()))


def hypergeometric(counts,N,t):
    den=comb(N,t)
    return sum(F(c,sum(counts.values()))*F(comb(N-w.bit_count(),t),den)
               for w,c in counts.items() if N-w.bit_count()>=t)


def check_edge_sets():
    rng=Random(42042)
    cases=lower_tests=upper_tests=0
    for n,k in ((4,3),(5,3),(6,3),(6,4),(7,4),(7,5)):
        q=k-1;N=comb(n,2);all_masks,on_masks=masks_of_colorings(n,q)
        un=witness_distribution(n,k,all_masks)
        sur=witness_distribution(n,k,on_masks)
        rho=F(onto(n,q),q**n)
        assert sum(un.values())==comb(n,k)*q**n
        assert sum(sur.values())==comb(n,k)*onto(n,q)
        if n<=5:
            selections=list(range(1<<N))
        else:
            selections=[0,(1<<N)-1]+[rng.randrange(1<<N) for _ in range(120)]
        by_t={}
        for S in selections:
            t=S.bit_count();lam=F(t*k,n*(n-1))
            p0,pon=mass(un,S),mass(sur,S)
            assert abs(p0-pon)<=1-rho
            for L in range(1,comb(k,2)+1):
                d=isqrt(2*L)
                if 2*d>q:
                    continue
                lower=exp(-d*L/(q*q))*(exp(-float(lam))-float(q*lam/(L+1)))-float(1-rho)
                assert float(pon)+1e-12>=max(0,lower)
                lower_tests+=1
            by_t.setdefault(t,[]).append(pon)
            cases+=1
        for t in range(N+1):
            lam=F(t*k,n*(n-1))
            avg0,avgon=hypergeometric(un,N,t),hypergeometric(sur,N,t)
            assert abs(avg0-avgon)<=1-rho
            upper=exp(-float(lam))+float(lam)*sqrt(2/k)+float(1-rho)
            assert float(avgon)<=upper+1e-12
            if n<=5:
                assert sum(by_t[t])/len(by_t[t])==avgon
                assert min(by_t[t])<=avgon
            upper_tests+=1
        print(f'Graph-read n={n}, k={k}: {len(selections)} read sets, {N+1} exact random-set averages')
    print(f'Graph-read totals: {cases} read sets, {lower_tests} finite lower-bound checks, '
          f'{upper_tests} hypergeometric upper-bound checks')


if __name__=='__main__':
    check_sampling()
    check_proper_coloring()
    check_edge_sets()
    print('PASS: negative-profile sampling and sharp graph-input locality floor')
