#!/usr/bin/env python3
"""Exact finite checks for clique/coloring closure and audit patching.

The polynomial theta approximation theorem is an external mathematical input.
The finite base circuits here use exhaustive clique DNFs, not an SDP solver.
"""
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations, product
from random import Random


@lru_cache(None)
def edges(n):
    return tuple(combinations(range(n), 2))


@lru_cache(None)
def clique_masks(n, k):
    return tuple(sum(1 << i for i, (a, b) in enumerate(edges(n))
                     if a in B and b in B)
                 for B in map(frozenset, combinations(range(n), k)))


def has_clique(n, k, x):
    return any(x & m == m for m in clique_masks(n, k))


def colorable(n, q, x):
    adj = [set() for _ in range(n)]
    for i, (a, b) in enumerate(edges(n)):
        if x >> i & 1:
            adj[a].add(b)
            adj[b].add(a)
    order = sorted(range(n), key=lambda j: (-len(adj[j]), j))
    colors = [-1] * n

    def rec(pos, used):
        if pos == n:
            return True
        a = order[pos]
        forbidden = {colors[b] for b in adj[a] if colors[b] >= 0}
        for c in range(min(q, used + 1)):
            if c not in forbidden:
                colors[a] = c
                if rec(pos + 1, max(used, c + 1)):
                    return True
        colors[a] = -1
        return False

    return rec(0, 0)


def partition_mask(n, colors):
    return sum(1 << i for i, (a, b) in enumerate(edges(n)) if colors[a] != colors[b])


def gap_graph(n, k, choice):
    # Anchor clique of size k-3, five designated cycle representatives,
    # every remaining vertex in blow-up part 0 or 1 as specified by choice.
    r = k - 3
    parts = list(range(5)) + [(choice >> i) & 1 for i in range(n-r-5)]
    assert len(parts) == n-r and set(parts) == set(range(5))
    return sum(1 << i for i, (a, b) in enumerate(edges(n))
               if a < r or b < r or (parts[a-r] - parts[b-r]) % 5 in (1, 4))


def check_closures():
    cases = pcount = ncount = gaps = 0
    for n in range(3, 6):
        for k in range(3, n+1):
            U = clique_masks(n,k)
            V = {partition_mask(n, chi) for chi in product(range(k-1),repeat=n)
                 if len(set(chi)) == k-1}
            for x in range(1 << len(edges(n))):
                p = has_clique(n,k,x)
                q = colorable(n,k-1,x)
                assert p == any(x & u == u for u in U)
                assert q == any(x & v == x for v in V)
                assert not (p and q)
                cases += 1
                pcount += p
                ncount += q
                gaps += not (p or q)
    print(f'Closure identities: {cases} graph/parameter cases; {pcount} positive, {ncount} negative, {gaps} gap')


def check_maximal_gaps():
    families = cases = additions = 0
    for n in range(5, 11):
        for k in range(3, min(n-2,7)+1):
            hs = {gap_graph(n,k,j) for j in range(1 << (n-k-2))}
            assert len(hs) == 1 << (n-k-2)
            for h in hs:
                assert has_clique(n,k-1,h) and not has_clique(n,k,h)
                assert colorable(n,k,h) and not colorable(n,k-1,h)
                for i in range(len(edges(n))):
                    if not (h >> i & 1):
                        assert has_clique(n,k,h | (1 << i))
                        additions += 1
                cases += 1
            families += 1
    print(f'Maximal gap graphs: {families} families, {cases} distinct instances, {additions} single-edge maximality checks')


def is_psd(A):
    """Exact rational Schur-complement PSD test (including zero pivots)."""
    M = [list(map(F,row)) for row in A]
    assert all(M[i][j] == M[j][i] for i in range(len(M)) for j in range(len(M)))
    while M:
        if any(M[i][i] < 0 for i in range(len(M))):
            return False
        pivot = next((i for i in range(len(M)) if M[i][i] > 0), None)
        if pivot is None:
            return not any(z for row in M for z in row)
        ids = [i for i in range(len(M)) if i != pivot]
        M = [[M[i][j]-M[i][pivot]*M[pivot][j]/M[pivot][pivot]
              for j in ids] for i in ids]
    return True


def check_theta_certificates():
    A = [[int((i-j)%5 in (1,4)) for j in range(5)] for i in range(5)]
    X = [[F(5*int(i==j)+3*A[i][j],25) for j in range(5)] for i in range(5)]
    assert is_psd(X)
    t = sum(map(sum,X))
    assert t == F(11,5) and sum(X[i][i] for i in range(5)) == 1
    c = F(9,4)
    dual = [[c*int(i==j)-1+F(11,8)*int(i!=j and not A[i][j])
             for j in range(5)] for i in range(5)]
    assert is_psd(dual)
    cases = entries = 0
    for r in range(11):
        k = r+3
        for isolates in range(4):
            n = r+5+isolates
            active = r+5
            T = r+t
            C = r+c
            primal = [[F(0) for j in range(n)] for i in range(n)]
            for i in range(active):
                for j in range(active):
                    if i<r and j<r:
                        primal[i][j] = 1/T
                    elif i>=r and j>=r:
                        primal[i][j] = t*X[i-r][j-r]/T
                    else:
                        z = j-r if i<r else i-r
                        primal[i][j] = sum(X[z])/T
            assert is_psd(primal)
            assert sum(primal[i][i] for i in range(n)) == 1
            assert sum(map(sum,primal)) == T
            upper = [[F(0) for j in range(n)] for i in range(n)]
            for i in range(active):
                for j in range(active):
                    upper[i][j] = C*int(i==j)-1
                    if i>=r and j>=r and i!=j and not A[i-r][j-r]:
                        upper[i][j] += C/c*F(11,8)
            for i in range(active,n):
                upper[i][i] = C-1
            assert is_psd(upper)
            for i in range(n):
                for j in range(n):
                    adjacent = (i!=j and i<active and j<active and
                                (i<r or j<r or A[i-r][j-r]))
                    if i!=j and not adjacent:
                        assert primal[i][j] == 0
                    else:
                        assert upper[i][j] == C*int(i==j)-1
                    entries += 1
            assert T == k-F(4,5) and C == k-F(3,4)
            assert T > k-F(9,10) and C+F(1,100) < k-F(3,5)
            cases += 1
    print(f'Rational theta certificates: {cases} joined/padded graphs, {entries} matrix support/dual checks')


def check_monotone_perturbation():
    # Test the rounding lemma on the actual small graph lattice with a
    # monotone sandwich proxy (omega+chi)/2 and adversarial rational errors.
    # This is not a computation of theta for general graphs.
    rng = Random(20261210)
    n = 5; N = len(edges(n)); eps = F(1,100*n*n)
    exact = []
    for x in range(1 << N):
        w = max(k for k in range(1,n+1) if has_clique(n,k,x))
        c = next(q for q in range(1,n+1) if colorable(n,q,x))
        exact.append((w,c,F(w+c,2)))
    checks = 0
    for _ in range(8):
        g = [z+eps*F(rng.randrange(17),16) for w,c,z in exact]
        h = [z+x.bit_count()*eps for x,z in enumerate(g)]
        for x,(w,c,z) in enumerate(exact):
            assert z<=h[x]<=z+F(1,100)
            for k in range(2,n+1):
                for threshold in (F(k)-F(9,10),F(k)-F(3,5)):
                    if w>=k: assert h[x]>=threshold
                    if c<=k-1: assert h[x]<threshold
            for j in range(N):
                if not (x>>j&1):
                    assert h[x]<=h[x|(1<<j)]
                    checks+=1
    print(f'Monotone error compensation: {checks} cover-edge comparisons')


def fixed_grid(values, left, right):
    # More candidate rational thresholds than values; disjoint radius-Delta/3 neighborhoods.
    M = len(values)+1
    step = (right-left)/(M+1)
    candidates = [left+j*step for j in range(1,M+1)]
    good = [t for t in candidates if all(abs(t-z)>=step/3 for z in values)]
    assert good
    return good[0],step/3


def check_grid():
    rng = Random(301)
    cases = 0
    for m in (1,2,8,32,128):
        for _ in range(15):
            left,right = F(1,20),F(1,10)
            vals = [F(rng.randrange(1001),10000) for _ in range(m)]
            threshold,gap = fixed_grid(vals,left,right)
            assert left<threshold<right and all(abs(threshold-z)>=gap for z in vals)
            for z in vals:
                for error in (-gap/2, gap/2):
                    assert (z>=threshold)==(z+error>=threshold)
            cases += 1
    print(f'Nonuniform threshold-grid fixtures: {cases}')


def audit(n, truth, seed, steps, first):
    rng = Random(seed)
    N = len(edges(n)); transcript=[]; answer=0
    for i in range(steps):
        # First query can be a designated gap graph; later queries depend on previous answer.
        x = first if i==0 and first is not None else rng.randrange(1<<N) ^ (answer*((1<<N)-1))
        answer = int(truth(x))
        transcript.append((x,answer))
    return transcript


def check_patching():
    # Evaluate actual monotone guard operations in parallel on the whole cube.
    # Use finite clique DNFs (and an optional extra gap term) as base fixtures.
    cases = total_points = comparisons = transcripts = gates = 0
    for n,k,reps in ((5,3,16),(6,3,12),(6,4,8)):
        N=len(edges(n)); size=1<<N; universe=(1<<size)-1
        columns = [sum(1<<x for x in range(size) if x>>j&1) for j in range(N)]
        def term(mask):
            z=universe
            for j in range(N):
                if mask>>j&1: z &= columns[j]
            return z
        def clause(mask):
            z=0
            for j in range(N):
                if not(mask>>j&1): z |= columns[j]
            return z
        clique=0
        for t in clique_masks(n,k): clique |= term(t)
        V = {partition_mask(n,chi) for chi in product(range(k-1),repeat=n) if len(set(chi))==k-1}
        neg=0
        for v in V: neg |= universe ^ clause(v)
        hs = sorted(gap_graph(n,k,j) for j in range(1<<(n-k-2)))
        for trial in range(reps):
            first=hs[0] if len(hs)>1 and trial%2==0 else None
            log = audit(n,lambda x:clique>>x&1,trial+100*n,24,first)
            queried = {x for x,y in log}
            H = next((h for h in hs if h not in queried),None)
            if H is None: continue
            assert not(clique>>H&1) and not(neg>>H&1)
            yes={x for x,y in log if y}; no={x for x,y in log if not y}
            assert all(H&x!=H for x in no)
            base=clique | (term(hs[0]) if trial%2 else 0)
            result=base; added=0
            for x in sorted(yes|{H}):
                result |= term(x)
                added += max(0,x.bit_count()-1)+1
            for x in sorted(no):
                result &= clause(x)
                added += max(0,N-x.bit_count()-1)+1
            assert added <= (len(yes)+len(no)+1)*(N+1)
            assert result&clique==clique and not(result&neg)
            assert result>>H&1 and not(clique>>H&1)
            assert audit(n,lambda x:result>>x&1,trial+100*n,24,first)==log
            for j in range(N):
                lower=universe^columns[j]
                assert ((result&lower)<<(1<<j)) & ~result == 0
                comparisons += size//2
            cases += 1; total_points += size; transcripts += len(log); gates += added
    print(f'Audit patching: {cases} actual guard constructions, {transcripts} adaptive answers, {total_points} cube values, {comparisons} cover comparisons, {gates} added gates')


if __name__ == '__main__':
    check_closures()
    check_maximal_gaps()
    check_theta_certificates()
    check_monotone_perturbation()
    check_grid()
    check_patching()
    print('PASS: clique/coloring closure, exact gap certificates and deterministic audit obstruction')
