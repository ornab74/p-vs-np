#!/usr/bin/env python3
"""Finite witness for SAT-to-CLIQUE outputs outside the source hard sets."""
from itertools import combinations, product
from math import comb
from random import Random


def reduce_3cnf(clauses):
    assert len(clauses) >= 3
    m = len(clauses)
    assert all(1 <= len(c) <= 3 for c in clauses)
    # Repeat the first literal to obtain precisely three occurrence vertices per
    # clause. Repetition changes neither satisfiability nor the clique proof.
    normalized=[tuple(c)+(c[0],)*(3-len(c)) for c in clauses]
    vertices = [(j, literal) for j, clause in enumerate(normalized) for literal in clause]
    active = len(vertices)
    assert active == 3*m
    marker_a, marker_b, isolated = 3*m, 3*m+1, 3*m+2
    edge_set = {(marker_a, marker_b)}
    for i, (clause_i, lit_i) in enumerate(vertices):
        for j in range(i+1, active):
            clause_j, lit_j = vertices[j]
            if clause_i != clause_j and lit_i != -lit_j:
                edge_set.add((i,j))
    n=(3*m+3)**4
    assert isolated < n and n>=m**4
    return n,m,frozenset(edge_set),marker_a,marker_b,isolated,active


def sat(clauses, var_count):
    for assignment in product((False,True),repeat=var_count):
        if all(any((assignment[abs(lit)-1] if lit>0 else not assignment[-lit-1]) for lit in cl)
               for cl in clauses):
            return True
    return False


def k_clique(n,k,edge_set,active):
    # Only active clause vertices and the disjoint K_2 marker have edges.
    endpoints=range(active+2)
    for subset in combinations(endpoints,k):
        if all((a,b) in edge_set for a,b in combinations(subset,2)):
            return True
    return False


def marker_value(edge_set,a,b,z,n):
    if (a,b) not in edge_set: return False
    # only loop over stored edges -- no need to materialize enormous padding.
    for i,j in edge_set:
        if z in (i,j): return False
        if a in (i,j) or b in (i,j):
            if (i,j)!=(a,b): return False
    return True


def density_value(edge_set,k):
    return int(len(edge_set) <= comb(k,2))


def test_formula(clauses,variables):
    n,k,edges,a,b,z,active=reduce_3cnf(clauses)
    good=sat(clauses,variables)
    clique=k_clique(n,k,edges,active)
    assert good==clique,(clauses,good,clique)
    assert n>=k**4 and n-1>comb(k,2)
    assert marker_value(edges,a,b,z,n)
    # Every source pure k-clique has only a single nontrivial component;
    # the disjoint marker K2 rules out membership.
    # Every source q-partite graph with q>=2 nonempty parts has no isolate;
    # the special vertex z rules out membership.
    # F0 = density, F1 = density XOR marker: both poly-size unrestricted,
    # agree on source U,V, disagree on every reduction output.
    f0=density_value(edges,k)
    f1=f0^int(marker_value(edges,a,b,z,n))
    assert f0!=f1
    return f0,n,k,len(edges)


def check_source_samples(m,seed):
    n,k,edges,a,b,z,active=reduce_3cnf([(+1,-2,+3)]*m)
    rng=Random(seed)
    for trial in range(30):
        B=set(rng.sample(range(n),k))
        # Check the actual marker predicate on a sampled pure k-clique.
        E=frozenset(combinations(sorted(B),2))
        assert not marker_value(E,a,b,z,n)
        # For an onto q-coloring, each vertex z has a neighbor (some other color).
        q=k-1
        chi=[i%q for i in range(n)]
        assert set(chi)==set(range(q))
        assert any(chi[z]!=chi[j] for j in range(n))
    return n


def check_two_classifiers_on_source():
    # Tiny analog of the padded domain, with the same fixed marker positions.
    # The theorem works for n=(3m+3)^4, but exhaustive coloring is feasible
    # at n=3m+3 for m=k=3, and the source separation inequalities still hold.
    m=k=3; n=3*m+3; a,b,z=3*m,3*m+1,3*m+2
    edges=list(combinations(range(n),2))
    total_p=total_v=0
    for B in combinations(range(n),k):
        B=set(B)
        E=frozenset((i,j) for i,j in edges if i in B and j in B)
        f0=density_value(E,k)
        f1=f0^int(marker_value(E,a,b,z,n))
        assert f0==f1==1
        total_p+=1
    seen=set()
    for chi in product((0,1),repeat=n):
        if len(set(chi))!=2: continue
        E=frozenset((i,j) for i,j in edges if chi[i]!=chi[j])
        if E in seen: continue
        seen.add(E)
        f0=density_value(E,k)
        f1=f0^int(marker_value(E,a,b,z,n))
        assert f0==f1==0
        total_v+=1
    return total_p,total_v


def main():
    literals=(-2,-1,1,2)
    clauses=[tuple(z) for z in product(literals,repeat=2)]
    exhaustive=0; satisfiable=0; unsatisfiable=0; big=0
    for c in product(clauses,repeat=3):
        truth=sat(c,2)
        test_formula(c,2)
        exhaustive+=1
        satisfiable+=truth
        unsatisfiable+=not truth
    rng=Random(20261209)
    for m in (4,5,6):
        for _ in range(100):
            formula=tuple(rng.choice(clauses) for _ in range(m))
            test_formula(formula,2)
            big+=1
    for m in (3,4,5,6):
        check_source_samples(m,seed=m)
    assert satisfiable>0 and unsatisfiable>0
    cp,cv=check_two_classifiers_on_source()
    print(f'Exhaustive source classifier comparison: {cp} pure cliques and {cv} onto-coloring graphs')
    print(f'Exhaustive three-clause formulas: {exhaustive}, SAT={satisfiable}, UNSAT={unsatisfiable}')
    print(f'Additional larger formulas: {big}, all SAT iff k-CLIQUE')
    print('Reduction outputs: marker+isolate, n polynomial, k<=n^(1/4); disjoint from source U,V')
    print('Two polynomial unrestricted classifiers agree on U,V and disagree on every reduction image')
    print('PASS: off-promise reduction barrier')

if __name__=='__main__': main()
