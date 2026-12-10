#!/usr/bin/env python3
"""Finite sunflower approximation and source-distribution error bounds.

The verifier builds actual approximators on small ordinary monotone DAGs.
The large-parameter checks use sufficient arithmetic, not huge hard domains.
"""

from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, product
from math import comb, factorial, isqrt
from random import Random

from verify_robust_clo import Circuit, Node


@lru_cache(maxsize=None)
def edges(n):
    return tuple(combinations(range(n), 2))


def clique_mask(n, selected):
    chosen = frozenset(selected)
    return sum(1 << i for i, (a, b) in enumerate(edges(n))
               if a in chosen and b in chosen)


def coloring_graph(colors):
    return sum(1 << i for i, (a, b) in enumerate(edges(len(colors)))
               if colors[a] != colors[b])


def indicator(n, selected, graph):
    mask = clique_mask(n, selected)
    return int(mask & graph == mask)


def family_value(n, family, graph):
    return int(any(indicator(n, selected, graph) for selected in family))


@lru_cache(maxsize=None)
def coloring_counts(n, q):
    full, onto = Counter(), Counter()
    for colors in product(range(q), repeat=n):
        graph = coloring_graph(colors)
        full[graph] += 1
        if len(set(colors)) == q:
            onto[graph] += 1
    return full, onto


def normalize(family):
    terms = {frozenset(term) if len(term) >= 2 else frozenset()
             for term in family}
    return frozenset(term for term in terms
                     if not any(other < term for other in terms))


def sunflower_core(flower):
    core = frozenset.intersection(*flower)
    return core if all(a & b == core for a, b in combinations(flower, 2)) else None


def prune(family, ell, p):
    maximum = (p - 1)**ell * factorial(ell)
    family = normalize(family)
    events = []
    while len(family) > maximum:
        ordered = sorted(family, key=lambda term: (len(term), tuple(sorted(term))))
        found = None
        for flower in combinations(ordered, p):
            core = sunflower_core(flower)
            if core is not None:
                found = (flower, core)
                break
        if found is None:
            raise AssertionError("Sunflower lemma violated by a finite family")
        flower, core = found
        previous_size = len(family)
        family = normalize((set(family) - set(flower)) | {core})
        assert len(family) < previous_size
        events.append((flower, core))
    return family, tuple(events)


@dataclass(frozen=True)
class Approximation:
    family: frozenset
    dropped: tuple
    sunflower_events: tuple
    gate_count: int
    maximum: int


def approximate(circuit, n, ell, p):
    if not isinstance(n, int) or n < 3:
        raise ValueError("Require an integer graph order at least three")
    if not isinstance(ell, int) or not 2 <= ell < n:
        raise ValueError("Require 2<=ell<n")
    if not isinstance(p, int) or p < 2:
        raise ValueError("Require integer p>=2")
    if circuit.width != len(edges(n)) or circuit.oracle_count:
        raise ValueError("Expected an ordinary circuit on the graph edge coordinates")
    families, dropped, events = [], [], []
    gate_count = 0
    maximum = (p - 1)**ell * factorial(ell)
    for index, node in enumerate(circuit.nodes):
        if node.kind == "input":
            if len(node.args) != 1 or not 0 <= node.args[0] < len(edges(n)):
                raise ValueError("Invalid input source")
            family = frozenset({frozenset(edges(n)[node.args[0]])})
        elif node.kind == "constant":
            if node.args not in ((0,), (1,)):
                raise ValueError("Invalid constant source")
            family = frozenset({frozenset()}) if node.args[0] else frozenset()
        elif node.kind in {"and", "or"}:
            if len(node.args) != 2 or any(not 0 <= child < index for child in node.args):
                raise ValueError("Circuit must be a topologically ordered binary DAG")
            gate_count += 1
            first, second = (families[child] for child in node.args)
            if node.kind == "or":
                candidates = first | second
            else:
                unions = {left | right for left in first for right in second}
                dropped.extend(term for term in unions if len(term) > ell)
                candidates = frozenset(term for term in unions if len(term) <= ell)
            family, local_events = prune(candidates, ell, p)
            events.extend(local_events)
        else:
            raise ValueError("Only ordinary monotone AND/OR circuits are supported")
        assert len(family) <= maximum
        assert all(len(term) == 0 or 2 <= len(term) <= ell for term in family)
        families.append(family)
    if not families or not 0 <= circuit.root < len(families):
        raise ValueError("Invalid output")
    assert len(dropped) <= gate_count * maximum**2
    assert len(events) <= gate_count * maximum**2
    return Approximation(families[circuit.root], tuple(dropped), tuple(events),
                         gate_count, maximum)


@lru_cache(maxsize=None)
def onto_count(n, q):
    return sum((-1)**i * comb(q, i) * (q-i)**n for i in range(q+1))


def finite_bound(n, k, ell, p, size):
    if not (isinstance(n, int) and isinstance(k, int) and 3 <= k < n):
        raise ValueError("Require 3<=k<n")
    if not (isinstance(ell, int) and 2 <= ell <= k-1):
        raise ValueError("Require 2<=ell<=k-1")
    if not (isinstance(p, int) and p >= 2 and isinstance(size, int) and size >= 1):
        raise ValueError("Require p>=2 and positive circuit size")
    q = k-1
    maximum = (p-1)**ell * factorial(ell)
    rho = Fraction(onto_count(n, q), q**n)
    completion = sum((-1)**i * comb(q-ell, i) * (q-i)**(n-ell)
                     for i in range(q-ell+1))
    falling = factorial(q) // factorial(q-ell)
    eta = Fraction(falling * completion, onto_count(n, q))
    r = Fraction(comb(ell, 2), q)
    a = Fraction(comb(n-ell-1, k-ell-1), comb(n, k))
    loss_positive = size * maximum**2 * a
    loss_negative = size * maximum**2 * r**p / rho
    lower_bound = max(Fraction(), min(1-loss_positive, eta-loss_negative))
    return {"rho": rho, "eta": eta, "r": r, "a": a, "M": maximum,
            "A": loss_positive, "B": loss_negative, "lower_bound": lower_bound}


def dnf_cliques(n, selected_sets):
    nodes = [Node("input", (i,)) for i in range(len(edges(n)))]
    index = {edge: i for i, edge in enumerate(edges(n))}
    roots = []
    for selected in selected_sets:
        sources = [index[pair] for pair in combinations(sorted(selected), 2)]
        if not sources:
            nodes.append(Node("constant", (1,)))
            root = len(nodes)-1
        else:
            root = sources[0]
            for source in sources[1:]:
                nodes.append(Node("and", (root, source)))
                root = len(nodes)-1
        roots.append(root)
    if not roots:
        nodes.append(Node("constant", (0,)))
        root = len(nodes)-1
    else:
        root = roots[0]
        for following in roots[1:]:
            nodes.append(Node("or", (root, following)))
            root = len(nodes)-1
    return Circuit(len(edges(n)), 0, tuple(nodes), root)


def circuit_fixtures(n, k):
    width = len(edges(n))
    circuits = [
        Circuit(width, 0, (Node("constant", (0,)),), 0),
        Circuit(width, 0, (Node("constant", (1,)),), 0),
        Circuit(width, 0, (Node("input", (0,)),), 0),
        dnf_cliques(n, combinations(range(n), 2)),
        dnf_cliques(n, combinations(range(n), k-1)),
        dnf_cliques(n, combinations(range(n), k)),
        dnf_cliques(n, [tuple(range(n))]),
    ]
    rng = Random(100*n+k)
    nodes = [Node("input", (i,)) for i in range(width)]
    for step in range(30):
        children = (rng.randrange(len(nodes)), rng.randrange(len(nodes)))
        nodes.append(Node("and" if step % 3 else "or", children))
        if step in (9, 19, 29):
            circuits.append(Circuit(width, 0, tuple(nodes), len(nodes)-1))
    return tuple(circuits)


def sunflower_gain(n, event, graph):
    flower, core = event
    return bool(indicator(n, core, graph)
                and not any(indicator(n, term, graph) for term in flower))


@lru_cache(maxsize=None)
def event_probability(n, q, event):
    full, _ = coloring_counts(n, q)
    return Fraction(sum(count for graph, count in full.items()
                        if sunflower_gain(n, event, graph)), q**n)


def verify_case(n, k, ell, p):
    q = k-1
    full, onto = coloring_counts(n, q)
    positives = tuple(clique_mask(n, selected)
                      for selected in combinations(range(n), k))
    assert sum(full.values()) == q**n
    assert sum(onto.values()) == onto_count(n, q)
    assert all(count == factorial(q) for count in onto.values())
    evaluations = dropped_count = replacement_count = 0
    fixtures = circuit_fixtures(n, k)
    for circuit in fixtures:
        result = approximate(circuit, n, ell, p)
        bound = finite_bound(n, k, ell, p, len(circuit.nodes))
        assert bound["rho"] == Fraction(sum(onto.values()), q**n)
        selected = tuple(range(ell))
        rainbow_count = sum(count for graph, count in onto.items()
                            if indicator(n, selected, graph))
        assert bound["eta"] == Fraction(rainbow_count, sum(onto.values()))
        assert bound["eta"] >= 1-bound["r"]/bound["rho"]
        values = {graph: circuit.values(graph, ())[circuit.root]
                  for graph in set(positives) | set(full)}
        approx_values = {graph: family_value(n, result.family, graph)
                         for graph in values}
        lost = {u for u in positives if values[u] and not approx_values[u]}
        gained = {v for v in full if not values[v] and approx_values[v]}
        assert all(any(indicator(n, term, u) for term in result.dropped) for u in lost)
        assert all(any(sunflower_gain(n, event, v)
                       for event in result.sunflower_events) for v in gained)
        positive_loss = Fraction(len(lost), len(positives))
        negative_loss_full = Fraction(sum(full[v] for v in gained), q**n)
        negative_loss_onto = Fraction(sum(onto[v] for v in gained), sum(onto.values()))
        assert positive_loss <= len(result.dropped)*bound["a"] <= bound["A"]
        assert negative_loss_full <= len(result.sunflower_events)*bound["r"]**p
        assert negative_loss_onto <= bound["B"]
        for term in result.dropped:
            prob = Fraction(sum(indicator(n, term, u) for u in positives), len(positives))
            assert prob <= bound["a"]
        for event in result.sunflower_events:
            assert event_probability(n, q, event) <= bound["r"]**p
        alpha = Fraction(sum(not values[u] for u in positives), len(positives))
        beta = Fraction(sum(count*values[v] for v, count in onto.items()), sum(onto.values()))
        if result.family:
            assert beta >= bound["eta"]-bound["B"]
        else:
            assert alpha >= 1-bound["A"]
        assert alpha+beta >= bound["lower_bound"]
        evaluations += len(values)
        dropped_count += len(result.dropped)
        replacement_count += len(result.sunflower_events)
    print(f"n={n} k={k} ell={ell} p={p}: DAGs={len(fixtures)}, "
          f"discarded sets={dropped_count}, sunflower replacements={replacement_count}")
    return len(fixtures), evaluations, dropped_count, replacement_count


def verify_independent_sunflowers():
    checked = sharp = 0
    for ell, q in ((2, 2), (2, 3), (2, 4), (3, 4)):
        n, p = 6, 3
        terms = tuple(frozenset(term) for term in combinations(range(n), ell))
        for flower in combinations(terms, p):
            core = sunflower_core(flower)
            if core is None:
                continue
            probability = event_probability(n, q, (flower, core))
            upper = Fraction(comb(ell, 2), q)**p
            assert probability <= upper
            checked += 1
            sharp += probability == upper
    return checked, sharp


def verify_large_arithmetic():
    checked = 0
    for log_n in (256, 512, 1024):
        n = 1 << log_n
        # This integer inequality is equivalent to 10 log_2(n)<=n^(1/16).
        assert (10*log_n)**16 <= n
        for k in (5, 16, 256, 1 << (log_n//4)):
            ell, q = isqrt(k), k-1
            assert 5 <= k and k**4 <= n and ell >= 2
            assert ell**2 <= k < (ell+1)**2
            assert comb(ell, 2)*2 < q
            missing_upper = Fraction(q*(q-1), n+q-1)
            assert missing_upper <= Fraction(k*k, n) <= Fraction(1, k*k) <= Fraction(1, 25)
            # Scaled exponents avoid floating-point roots and enormous q**n.
            assert ell + 10*ell - 12*(ell+1) == -ell-12
            assert ell + 10*ell - 160*ell == -149*ell
            assert log_n*(ell+12) >= 16
            assert log_n*149*ell >= 64
            checked += 1
    return checked


def verify_original_measure_identities():
    circuit_checks = union_checks = 0
    for n, k in ((4, 3), (5, 4), (6, 5)):
        q = k-1
        full, onto = coloring_counts(n, q)
        nonconstant = Counter({graph: count for graph, count in full.items() if graph})
        omitted = Counter({graph: count for graph, count in nonconstant.items()
                           if graph not in onto})
        retained = Fraction(sum(onto.values()), sum(nonconstant.values()))
        assert retained == Fraction(onto_count(n, q), q**n-q)
        positives = tuple(clique_mask(n, chosen) for chosen in combinations(range(n), k))
        for circuit in circuit_fixtures(n, k):
            values = {graph: circuit.values(graph, ())[circuit.root]
                      for graph in set(positives) | set(nonconstant)}
            alpha = Fraction(sum(not values[u] for u in positives), len(positives))
            beta_on = Fraction(sum(count*values[v] for v, count in onto.items()), sum(onto.values()))
            beta_nc = Fraction(sum(count*values[v] for v, count in nonconstant.items()),
                               sum(nonconstant.values()))
            beta_off = (Fraction(sum(count*values[v] for v, count in omitted.items()),
                                 sum(omitted.values())) if omitted else Fraction())
            assert beta_nc == retained*beta_on + (1-retained)*beta_off
            assert alpha+beta_nc-retained*(alpha+beta_on) == (1-retained)*(alpha+beta_off)
            assert alpha+beta_nc >= retained*(alpha+beta_on)
            circuit_checks += 1
        rectangles = (
            ({u for u in positives if u & 1}, {v for v in nonconstant if v & 1}),
            ({u for u in positives if u & 2}, {v for v in nonconstant if not v & 2}),
            (set(positives[::2]), {v for v in nonconstant if v & 4}),
        )
        in_union = lambda u, v: any(u in a and v in b for a, b in rectangles)
        full_mass = Fraction(sum(count for u in positives for v, count in nonconstant.items()
                                 if in_union(u, v)), len(positives)*sum(nonconstant.values()))
        source_mass = Fraction(sum(count for u in positives for v, count in onto.items()
                                   if in_union(u, v)), len(positives)*sum(onto.values()))
        retained_mass = Fraction(sum(count for u in positives for v, count in onto.items()
                                     if in_union(u, v)), len(positives)*sum(nonconstant.values()))
        assert retained_mass == retained*source_mass <= full_mass
        union_checks += 1
    return circuit_checks, union_checks


def verify_invalid():
    bad = (
        lambda: finite_bound(4, 4, 2, 2, 1),
        lambda: finite_bound(5, 3, 3, 2, 1),
        lambda: finite_bound(5, 3, 2, 1, 1),
        lambda: finite_bound(5, 3, 2, 2, 0),
        lambda: approximate(Circuit(6, 1, (Node("oracle", (0,)),), 0), 4, 2, 2),
        lambda: approximate(Circuit(6, 0, (Node("input", (0,)),), 0), 4, 1, 2),
    )
    for action in bad:
        try:
            action()
        except ValueError:
            pass
        else:
            raise AssertionError("Invalid request was not rejected")
    return len(bad)


def main():
    cases = ((4, 3, 2, 2), (4, 3, 2, 3), (5, 3, 2, 2),
             (5, 4, 2, 2), (5, 4, 3, 2), (6, 4, 2, 2),
             (6, 4, 2, 3), (6, 5, 2, 3), (6, 5, 3, 2))
    totals = [0, 0, 0, 0]
    for case in cases:
        for i, value in enumerate(verify_case(*case)):
            totals[i] += value
    flowers, sharp = verify_independent_sunflowers()
    arithmetic, invalid = verify_large_arithmetic(), verify_invalid()
    original_errors, original_unions = verify_original_measure_identities()
    print(f"finite parameter cases={len(cases)}; ordinary DAG instances={totals[0]}; "
          f"hard-graph evaluations={totals[1]}")
    print(f"discarded-set events={totals[2]}; sunflower replacements={totals[3]}")
    print(f"independent sunflower gains={flowers}; sharp gains={sharp}; "
          f"large arithmetic cases={arithmetic}; invalid requests={invalid}")
    print(f"original-domain error identities={original_errors}; "
          f"rectangle-union conditioning identities={original_unions}")
    print("PASS: directional sunflower approximation and exact source-measure error bounds")
    print("Scope: finite constructions; the asymptotic distributional bound uses the written proof.")


if __name__ == "__main__":
    main()

