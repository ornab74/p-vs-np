#!/usr/bin/env python3
"""Finite reference compiler for deterministic KW reachability classes.

Exhaustive hard-pair enumeration is intentional; it is not a succinct compiler.
"""
from collections import defaultdict
from itertools import product
from random import Random


def value_table(nodes, x, oracle=()):
    out = []
    for op, *args in nodes:
        if op == 'x':
            a = (x >> args[0]) & 1
        elif op == 'neg':
            a = 1 - ((x >> args[0]) & 1)
        elif op == 'const':
            a = args[0]
        elif op == 'oracle':
            a = oracle[args[0]]
        elif op in ('and', 'or'):
            l, r = (out[i] for i in args)
            a = l & r if op == 'and' else l | r
        else:
            raise ValueError(op)
        out.append(a)
    return out


def reachability(nodes, root, U, V):
    tables = {x: value_table(nodes, x) for x in U | V}
    rows = [defaultdict(set) for _ in nodes]
    reversed_pairs = set()
    for u, v in product(U, V):
        g = root
        while True:
            assert tables[u][g] == 1 and tables[v][g] == 0
            rows[g][u].add(v)
            op, *a = nodes[g]
            if op in ('x', 'neg'):
                if op == 'neg':
                    reversed_pairs.add((u, v))
                break
            assert op in ('and', 'or')
            point, bit = (u, 1) if op == 'or' else (v, 0)
            g = next(h for h in a if tables[point][h] == bit)
    return tables, rows, reversed_pairs


def compile_rows(nodes, root, U, V):
    """Build a monotone DAG, one state per distinct nonempty row neighborhood."""
    U, V = set(U), set(V)
    if not U or not V or any(u & v == u for u, v in product(U, V)):
        raise ValueError('Require nonempty monotonically separable sides')
    tab, rows, rev = reachability(nodes, root, U, V)
    classes = []
    for row in rows:
        groups = defaultdict(set)
        for u, neighbors in row.items():
            groups[frozenset(neighbors)].add(u)
        classes.append([(frozenset(P), Q) for Q, P in groups.items()])
    W = max(map(len, classes))
    built, promises, sources = [], [], {}
    roots = {}

    def add(op, *args):
        built.append((op, *args))
        return len(built) - 1

    def source(i):
        if i not in sources:
            sources[i] = add('x', i)
        return sources[i]

    def combine(op, children):
        children = list(dict.fromkeys(children))
        assert children
        r = children[0]
        for h in children[1:]:
            r = add(op, r, h)
        return r

    def child_states(h, positives, negatives):
        selected = []
        covered = set()
        for j, (P, Q) in enumerate(classes[h]):
            if P & positives:
                assert negatives <= Q
                covered.update(P & positives)
                selected.append(roots[h, j])
        assert covered == positives
        return selected

    for g, (op, *a) in enumerate(nodes):
        for j, (P, Q) in enumerate(classes[g]):
            if op == 'x':
                r = source(a[0])
            elif op == 'neg':
                r = add('oracle', len(promises))
                promises.append((P, Q))
            elif op == 'or':
                selected = []
                for b, h in enumerate(a):
                    P_b = {u for u in P if next(i for i, c in enumerate(a) if tab[u][c]) == b}
                    if P_b:
                        selected += child_states(h, P_b, Q)
                r = combine('or', selected)
            elif op == 'and':
                branches = []
                for b, h in enumerate(a):
                    Q_b = {v for v in Q if next(i for i, c in enumerate(a) if not tab[v][c]) == b}
                    if Q_b:
                        branches.append(combine('or', child_states(h, P, Q_b)))
                r = combine('and', branches)
            else:
                raise AssertionError('A constant cannot be reached with a 1/0 invariant')
            roots[g, j] = r
    assert classes[root] == [(frozenset(U), frozenset(V))]
    assert len(built) <= 2 * len(nodes) * W**2
    assert len(promises) <= len(nodes) * W
    union = set().union(*(set(product(P, Q)) for P, Q in promises))
    assert union == rev
    return tuple(built), roots[root, 0], tuple(promises), W, classes


def dual(nodes):
    return tuple(('or' if op == 'and' else 'and', *a) if op in ('and', 'or')
                 else ('const', 1-a[0]) if op == 'const' else (op, *a)
                 for op, *a in nodes)


def compile_columns(nodes, root, U, V, width):
    mask = (1 << width) - 1
    flip = lambda S: frozenset(mask ^ x for x in S)
    out, r, promises, W, _ = compile_rows(dual(nodes), root, flip(V), flip(U))
    return dual(out), r, tuple((flip(Q), flip(P)) for P, Q in promises), W


def check_compiled(nodes, root, U, V, promises):
    # Extremal total monotone interpretations, including forced closures.
    for x in U:
        lo = tuple(int(any(u & x == u for u in P)) for P, Q in promises)
        assert value_table(nodes, x, lo)[root] == 1
    for x in V:
        hi = tuple(int(not any(x & v == x for v in Q)) for P, Q in promises)
        assert value_table(nodes, x, hi)[root] == 0


def check_case(nodes, root, U, V, width):
    _, _, rev = reachability(nodes, root, U, V)
    a = compile_rows(nodes, root, U, V)
    b = compile_columns(nodes, root, U, V, width)
    for out, r, promises, W in (a[:4], b):
        assert all(op != 'neg' for op, *_ in out)
        check_compiled(out, r, U, V, promises)
        assert set().union(*(set(product(P, Q)) for P, Q in promises)) == rev
        assert len(out) <= 2 * len(nodes) * W**2
    return len(rev), a[3], b[3]


def tagged_equality(t):
    nodes = [('x', i) for i in range(2*t+1)] + [('neg', 2*t+1)]
    z, neg_w = 2*t, 2*t+1

    def gate(op, l, r):
        nodes.append((op, l, r))
        return len(nodes)-1

    success = gate('or', gate('and', neg_w, z), z)
    h = success
    for i in reversed(range(t)):
        a, b = 2*i, 2*i+1
        B1 = gate('and', gate('or', z, a), h)
        B0 = gate('and', gate('or', z, b), h)
        h = gate('or', gate('and', B1, a), B0)
    tags = [sum(1 << (2*i + (1-((j >> i)&1))) for i in range(t)) for j in range(1 << t)]
    U = {a | (1 << z) for a in tags}
    V = {a | (1 << (z+1)) for a in tags}
    return tuple(nodes), h, success, U, V


def verify_equality():
    pair_count = cube_count = 0
    for t in range(1, 7):
        nodes, root, success, U, V = tagged_equality(t)
        assert len(nodes) == 8*t+4
        mask = (1 << (2*t))-1
        expected = {(u, v) for u, v in product(U, V) if u & mask == v & mask}
        _, rows, rev = reachability(nodes, root, U, V)
        assert rev == expected == set((u, v) for u, Q in rows[success].items() for v in Q)
        assert len(expected) == 1 << t
        assert len({frozenset(Q) for Q in rows[success].values()}) == 1 << t
        _, wr, wc = check_case(nodes, root, U, V, 2*t+2)
        assert wr >= 1 << t and wc >= 1 << t
        pair_count += len(U)*len(V)
        for x in range(1 << (2*t+2)):
            assert value_table(nodes, x)[root] == (x >> (2*t)) & 1
            cube_count += 1
    return pair_count, cube_count


def dnf(table, width):
    nodes = [('x', i) for i in range(width)] + [('neg', i) for i in range(width)]
    nodes += [('const', 0), ('const', 1)]
    root = 2*width
    for x in range(1 << width):
        if table >> x & 1:
            r = 2*width+1
            for i in range(width):
                nodes.append(('and', r, i if x >> i & 1 else width+i))
                r = len(nodes)-1
            nodes.append(('or', root, r))
            root = len(nodes)-1
    return tuple(nodes), root


def verify_general():
    cases = pairs = 0
    for table in range(16):
        nodes, root = dnf(table, 2)
        for Ubits, Vbits in product(range(1, 16), repeat=2):
            if Ubits & ~table or Vbits & table:
                continue
            U = {i for i in range(4) if Ubits >> i & 1}
            V = {i for i in range(4) if Vbits >> i & 1}
            if any(u & v == u for u, v in product(U, V)):
                continue
            check_case(nodes, root, U, V, 2)
            cases += 1
            pairs += len(U)*len(V)
    rng = Random(1209)
    for trial in range(500):
        width = 4
        nodes = [('x', i) for i in range(width)] + [('neg', i) for i in range(width)]
        for j in range(12):
            nodes.append((rng.choice(('and', 'or')), rng.randrange(len(nodes)), rng.randrange(len(nodes))))
        root = len(nodes)-1
        # Same Hamming layer gives separate antichains and cross separation.
        layer = [x for x in range(16) if x.bit_count() == 2]
        U = {x for x in layer if value_table(nodes, x)[root]}
        V = set(layer)-U
        if U and V:
            check_case(nodes, root, U, V, width)
            cases += 1
            pairs += len(U)*len(V)
    return cases, pairs


def verify_cover_bound():
    # Every assignment of the M diagonal pairs to R rectangles yields disjoint
    # groups. Even the minimal cover for that assignment contains each square.
    cases = 0
    for M in range(1, 7):
        for R in range(1, 5):
            for labels in product(range(R), repeat=M):
                sizes = [labels.count(j) for j in range(R)]
                union = sum(a == b for a, b in product(labels, repeat=2))
                assert union == sum(s*s for s in sizes)
                assert R*union >= M*M
                cases += 1
    return cases


if __name__ == '__main__':
    p, c = verify_equality()
    cases, pairs = verify_general()
    covers = verify_cover_bound()
    print(f'Equality wrappers: {p} hard pairs, {c} full-cube evaluations')
    print(f'General compiler: {cases} hard-domain cases, {pairs} hard pairs, both row and column variants')
    print(f'Diagonal cover: {covers} group assignments')
    print('PASS: exact reachability-locality compiler and exponential defect-cover obstruction')
