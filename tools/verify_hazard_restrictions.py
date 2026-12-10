#!/usr/bin/env python3
"""Exact finite checks for one-sided hazard restriction bounds."""
from collections import Counter
from fractions import Fraction
from itertools import combinations
from math import comb
import random


def subsets(xs):
    xs = tuple(sorted(xs))
    for i in range(len(xs)+1):
        for S in combinations(xs, i):
            yield frozenset(S)


def edges(V):
    return frozenset(combinations(sorted(V), 2))


def main():
    count = Counter()
    rng = random.Random(299)
    for n, k in ((4, 2), (5, 2), (5, 3)):
        V = frozenset(range(n))
        E = edges(V)
        Slist = list(map(frozenset, combinations(range(n), k)))
        B = len(Slist)
        P = {S: edges(S) for S in Slist}
        As = [A for A in subsets(V) if len(A) >= k]
        # Each term is the clique indicator AND a private set of tautologies.
        # Ordinary Boolean behavior is exactly CLIQUE; definite acceptance of
        # this explicit NNF is evaluated using lower literal endpoints.
        for variant in range(5):
            G = {S: frozenset(e for e in E if rng.randrange(5) < variant)
                 for S in Slist}

            def lower(ones, zeros):
                return any(P[S] <= ones and G[S] <= ones | zeros for S in Slist)

            rmin = {}
            for S in Slist:
                rmin[S] = min(len(R) for R in subsets(V-S)
                              if lower(P[S], E-edges(V-R)))
            gamma = {}
            for A in As:
                EA = edges(A)
                for X in subsets(EA):
                    assert not lower(X, E-EA) or any(P[S] <= X for S in Slist)
                    count['sound_mask_graphs'] += 1
                gamma[A] = Fraction(sum(lower(P[S], E-EA) for S in Slist if S <= A),
                                    comb(len(A), k))
            for m in range(k, n+1):
                fixed = [A for A in As if len(A) == m]
                avg = sum(gamma[A] for A in fixed) / len(fixed)
                for r in range(n-m+1):
                    alpha = Fraction(sum(v <= r for v in rmin.values()), B)
                    q = Fraction(comb(n-k-r, m-k), comb(n-k, m-k))
                    assert avg >= alpha*q
                    count['restriction_inequalities'] += 1
        # Verify the decreasing-event probability bound by enumeration.
        for S in Slist:
            for Z in subsets(E-P[S]):
                W = {v for v in V-S if any(tuple(sorted((u, v))) in Z for u in S)}
                d = len(Z & edges(V-S-W))
                for p in (Fraction(1, 3), Fraction(1, 2), Fraction(2, 3)):
                    actual = sum(p**len(T)*(1-p)**(n-k-len(T))
                                 for T in subsets(V-S) if not (Z & edges(S|T)))
                    bound = (1-p)**len(W)*(1-p*p)**d
                    assert actual >= bound
                    count['zero_profile_inequalities'] += 1
        # List selector: first l lexicographic clique witnesses, if present.
        for l in (1, 2):
            def listed(X):
                return [S for S in Slist if P[S] <= X][:l]
            rmin = {}
            for S in Slist:
                good = []
                for R in subsets(V-S):
                    unknown = edges(V-R)-P[S]
                    if all(S in listed(P[S]|X) for X in subsets(unknown)):
                        good.append(len(R))
                    count['selector_partial_assignments'] += 1
                rmin[S] = min(good)
            for m in range(k, n+1):
                for r in range(n-m+1):
                    alpha = Fraction(sum(v <= r for v in rmin.values()), B)
                    q = Fraction(comb(n-k-r, m-k), comb(n-k, m-k))
                    assert alpha*q <= Fraction(l, comb(m, k))
                    count['selector_inequalities'] += 1
    for key, value in sorted(count.items()):
        print(f'{key}: {value}')
    print('PASS: finite checks only; no unrestricted circuit lower bound.')


if __name__ == '__main__':
    main()
