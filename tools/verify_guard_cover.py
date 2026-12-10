#!/usr/bin/env python3
"""Exact finite checks for the clique-guard covering tradeoff.

All mixed candidate subsets in the n=4,k=3 case use one fixed canonical order.
The combinatorial enumeration is a reference check, not an efficient compiler.
"""

from fractions import Fraction
from functools import lru_cache
from itertools import combinations, product
from math import ceil, comb, log


@lru_cache(maxsize=None)
def positive_sets(n, k):
    return tuple(frozenset(b) for b in combinations(range(n), k))


@lru_cache(maxsize=None)
def surjective_colorings(n, k):
    q = k - 1
    return tuple(c for c in product(range(q), repeat=n) if len(set(c)) == q)


def rainbow(coloring, guard):
    return len({coloring[v] for v in guard}) == len(guard)


@lru_cache(maxsize=None)
def rainbow_mass(n, k, size):
    colors = surjective_colorings(n, k)
    assert colors
    guard = frozenset(range(size))
    return Fraction(sum(rainbow(c, guard) for c in colors), len(colors))


def positive_partition(n, k, guards):
    """Return nonempty first-containing-guard classes, or reject a noncover."""
    assert len(set(guards)) == len(guards)
    classes = [[] for _ in guards]
    for positive in positive_sets(n, k):
        for index, guard in enumerate(guards):
            if guard <= positive:
                classes[index].append(positive)
                break
        else:
            raise ValueError("Guard family leaves a positive uncovered")
    return tuple((guard, tuple(cell)) for guard, cell in zip(guards, classes) if cell)


def check_family(n, k, guards, *, enumerate_pairs):
    cells = positive_partition(n, k, guards)
    positives = positive_sets(n, k)
    weights = [Fraction(len(cell), len(positives)) for _, cell in cells]
    assert sum(weights) == 1
    assert all(sum(b in cell for _, cell in cells) == 1 for b in positives)
    locality = sum(weight * rainbow_mass(n, k, len(guard))
                   for weight, (guard, _) in zip(weights, cells))

    if enumerate_pairs:
        colors = surjective_colorings(n, k)
        hits = sum(any(b in cell and rainbow(c, guard) for guard, cell in cells)
                   for b in positives for c in colors)
        assert locality == Fraction(hits, len(positives) * len(colors))

    for weight, (guard, _) in zip(weights, cells):
        containment_mass = Fraction(comb(n - len(guard), k - len(guard)), comb(n, k))
        assert weight <= containment_mass <= Fraction(k, n) ** len(guard)

    uniform = len({len(guard) for guard, _ in cells}) == 1
    if uniform:
        size = len(cells[0][0])
        assert locality == rainbow_mass(n, k, size)
        assert len(cells) >= Fraction(comb(n, size), comb(k, size))

    inequalities = 0
    for threshold in range(2, k + 1):
        alpha = rainbow_mass(n, k, threshold - 1)
        if not alpha or locality >= alpha:
            continue
        small_mass = sum(weight for weight, (guard, _) in zip(weights, cells)
                         if len(guard) < threshold)
        assert small_mass <= locality / alpha
        lower_bound = (1 - locality / alpha) * Fraction(n, k) ** threshold
        large_terms = sum(len(guard) >= threshold for guard, _ in cells)
        assert len(cells) >= large_terms >= lower_bound
        inequalities += 1
    return inequalities, uniform


def greedy_cover(n, k, size):
    positives = positive_sets(n, k)
    candidates = tuple(frozenset(s) for s in combinations(range(n), size))
    coverage = tuple(frozenset(i for i, b in enumerate(positives) if s <= b)
                     for s in candidates)
    remaining = set(range(len(positives)))
    selected = []
    p = Fraction(comb(k, size), comb(n, size))
    while remaining:
        winner = max(range(len(candidates)), key=lambda j: len(coverage[j] & remaining))
        gained = coverage[winner] & remaining
        assert gained and len(gained) >= p * len(remaining)
        selected.append(candidates[winner])
        remaining -= gained
    assert len(set(selected)) == len(selected)
    return tuple(selected)


def main():
    n, k = 4, 3
    pool = tuple(frozenset(s) for size in (2, 3) for s in combinations(range(n), size))
    attempted = 1 << len(pool)
    covered = uniform_cases = mixed_inequalities = 0
    for mask in range(attempted):
        guards = tuple(s for i, s in enumerate(pool) if mask & (1 << i))
        try:
            count, uniform = check_family(n, k, guards, enumerate_pairs=True)
        except ValueError:
            continue
        covered += 1
        uniform_cases += int(uniform)
        mixed_inequalities += count

    greedy_cases = [(6, 4, 2), (6, 4, 3), (6, 4, 4), (7, 4, 3)]
    for n, k, size in greedy_cases:
        guards = greedy_cover(n, k, size)
        p = Fraction(comb(k, size), comb(n, size))
        number_positive = comb(n, k)
        limit = ceil((log(number_positive) + 1) / float(p))
        # Exact rational checks verify the rounding used for these finite cases.
        assert number_positive * (1 - p) ** limit < 1
        assert len(guards) <= min(comb(n, size), limit)
        check_family(n, k, guards, enumerate_pairs=False)
        print(f"greedy cover n={n} k={k} s={size}: guards={len(guards)}, "
              f"counting lower={1/p}, upper={min(comb(n,size),limit)}")

    # Check the exact missing-color estimate used by the asymptotic argument.
    for n, k in ((625, 5), (1296, 6), (4096, 8)):
        q = k - 1
        assert k**4 <= n
        missing_bound = Fraction(q * (q - 1)**n, q**n)
        assert missing_bound < Fraction(1, 2)
        threshold = next(t for t in range(2, k + 1) if 2*t*(t-1) > q)
        assert all(2*s*(s-1) <= q for s in range(2, threshold))
        assert 1 - 2 * Fraction(1, 16) == Fraction(7, 8)

    assert covered > 0 and mixed_inequalities > 0 and uniform_cases > 0
    print(f"candidate guard subsets={attempted}; covering families={covered}; "
          f"uniform active-size families={uniform_cases}")
    print(f"exact mixed-size inequalities={mixed_inequalities}; "
          f"greedy cover cases={len(greedy_cases)}; source-range checks=3")
    print("PASS: finite guard-cover tradeoffs; no unrestricted circuit-size claim")


if __name__ == "__main__":
    main()
