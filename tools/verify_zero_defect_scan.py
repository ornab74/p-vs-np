#!/usr/bin/env python3
"""Check the function-preserving, zero-reached-defect KW scan wrapper."""
from itertools import combinations, product
from math import comb
from verify_kw_reachability import dnf, value_table, compile_rows, compile_columns, check_compiled


def scan_wrap(nodes, root, width, order=None):
    order = tuple(range(width)) if order is None else tuple(order)
    if sorted(order) != list(range(width)):
        raise ValueError('Order must be a permutation of all coordinates')
    nodes = list(nodes)
    sources = {a[0]: j for j, (op, *a) in enumerate(nodes) if op == 'x'}
    before = len(nodes)
    for i in reversed(order):
        if i not in sources:
            sources[i] = len(nodes)
            nodes.append(('x', i))
        nodes.append(('and', sources[i], root))
        nodes.append(('or', len(nodes)-1, root))
        root = len(nodes)-1
    assert len(nodes) <= before+3*width
    return tuple(nodes), root


def terminal(nodes, root, pos, neg):
    g = root
    while True:
        assert pos[g] == 1 and neg[g] == 0
        op, *a = nodes[g]
        if op in ('x', 'neg'):
            return op, a[0]
        assert op in ('and', 'or')
        values, target = (pos, 1) if op == 'or' else (neg, 0)
        g = next(h for h in a if values[h] == target)


def check_pairs(nodes, root, U, V, order):
    tables = {x: value_table(nodes, x) for x in U | V}
    count = 0
    for u, v in product(U, V):
        differing = [i for i in order if u >> i & 1 and not v >> i & 1]
        if not differing:
            continue
        assert terminal(nodes, root, tables[u], tables[v]) == ('x', differing[0])
        count += 1
    return count


def check_all_small_functions():
    functions = cubes = pairs = 0
    for width in (1, 2, 3):
        for table in range(1 << (1 << width)):
            nodes, root = dnf(table, width)
            U = {x for x in range(1 << width) if table >> x & 1}
            V = set(range(1 << width))-U
            for order in (tuple(range(width)), tuple(reversed(range(width)))):
                wrapped, r = scan_wrap(nodes, root, width, order)
                for x in range(1 << width):
                    assert value_table(wrapped, x)[r] == (table >> x) & 1
                    cubes += 1
                pairs += check_pairs(wrapped, r, U, V, order)
            functions += 1
    return functions, cubes, pairs


def density_separator(width, c):
    # Start with threshold >= c+1 and complement each node by De Morgan.
    nodes = [('x', i) for i in range(width)] + [('const', 0), ('const', 1)]
    zero, one = width, width+1
    previous = [one]+[zero]*(c+1)
    for i in range(width):
        current = [one]
        for j in range(1, c+2):
            nodes.append(('and', i, previous[j-1]))
            nodes.append(('or', previous[j], len(nodes)-1))
            current.append(len(nodes)-1)
        previous = current
    negated = tuple(('neg', *a) if op == 'x' else ('const', 1-a[0]) if op == 'const'
                    else ('or' if op == 'and' else 'and', *a) for op, *a in nodes)
    return negated, previous[c+1]


def source_domains(n, k):
    edges = tuple(combinations(range(n), 2))
    U = {sum(1 << i for i, (a, b) in enumerate(edges) if a in B and b in B)
         for B in map(set, combinations(range(n), k))}
    V = {sum(1 << i for i, (a, b) in enumerate(edges) if chi[a] != chi[b])
         for chi in product(range(k-1), repeat=n) if len(set(chi)) == k-1}
    return U, V


def verify_source():
    total_pairs = total_cube = compiles = 0
    for n, k in ((5, 3), (6, 3), (7, 3), (8, 4)):
        width, c = comb(n, 2), comb(k, 2)
        assert n-1 > c
        U, V = source_domains(n, k)
        assert all(u.bit_count() == c for u in U)
        assert all(v.bit_count() >= n-1 for v in V)
        nodes, root = density_separator(width, c)
        wrapped, r = scan_wrap(nodes, root, width)
        assert len(wrapped) <= 2*width*(c+1)+4*width+2
        assert all(value_table(wrapped, u)[r] == 1 for u in U)
        assert all(value_table(wrapped, v)[r] == 0 for v in V)
        assert all(value_table(nodes, x)[root] == int(x.bit_count() <= c) for x in U | V)
        checked = check_pairs(wrapped, r, U, V, tuple(range(width)))
        assert checked == len(U)*len(V)
        total_pairs += checked
        if n == 5:
            for x in range(1 << width):
                assert value_table(wrapped, x)[r] == int(x.bit_count() <= c)
                total_cube += 1
            # The new reachability compiler can handle small zero-defect domains.
            for out, rr, promises, W in (compile_rows(wrapped, r, U, V)[:4],
                                           compile_columns(wrapped, r, U, V, width)):
                assert not promises
                check_compiled(out, rr, U, V, promises)
                compiles += 1
        print(f'Source n={n} k={k}: wrapped nodes={len(wrapped)}, hard pairs={checked}, reversed=0')
    return total_pairs, total_cube, compiles


if __name__ == '__main__':
    f, c, p = check_all_small_functions()
    sp, sc, compiles = verify_source()
    print(f'All small truth tables: {f} functions, {c} full-cube evaluations, {p} oriented hard pairs')
    print(f'Source: {sp} hard pairs, {sc} full-cube evaluations, {compiles} actual monotone compilations')
    print('PASS: zero reached-path defect is universally attainable with linear overhead')
