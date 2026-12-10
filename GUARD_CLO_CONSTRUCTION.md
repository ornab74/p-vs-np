# A Constructive Guard-Based CLO Reference

## Status and attribution

This note implements a complete robust construction with large positive oracle
sides. Its CLIQUE specialization reproduces the construction in
Krajicek--Oliveira, [Section 4, Lemma 2](https://arxiv.org/html/1704.06241v3),
which yields their `n^{O_epsilon(sqrt(k))}` upper bound. That construction and
asymptotic rate are established results, not new unrestricted lower bounds.

The contribution here is an explicit general guard contract, exact finite
locality formulas for both coloring measures used in this repository, and an
executable implementation that checks robust correctness. It makes concrete
which oracle promises differ from the eliminable monochromatic anchors in
[HYBRID_CLO_PROTOCOL_CONTRACT.md](HYBRID_CLO_PROTOCOL_CONTRACT.md).

## 1. General partition-and-guard theorem

Let `U,V subseteq {0,1}^N` be monotonically separable: no positive point lies
coordinatewise below a negative point. Let `U_1,...,U_r` partition `U` into
nonempty sets. Suppose ordinary monotone guard functions `g_j` satisfy

```text
g_j(u)=1 for every u in U_j.
```

Define the negative oracle promises and outer circuit by

```text
V_j = {v in V : g_j(v)=1},
D(x,y) = OR_{j=1}^r (g_j(x) AND y_j),
y_j = y[U_j,V_j].
```

### Theorem

This is a robust CLO separating `U,V`. Its positive sides satisfy `A_1`, and
under any product distribution `D_U x D_V` its union locality is exactly

```text
mu = sum_j D_U(U_j) * Pr_{v~D_V}[g_j(v)=1].
```

If all guards have negative acceptance at most `eta`, then `mu<=eta`.

### Proof

Fix any allowed monotone interpretation of every oracle. A positive `u` belongs
to one part `U_j`, where both its guard and its oracle equal one, so the outer
OR accepts. For a negative `v`, each term is zero: either its guard is zero or
its guard is one, in which case `v in V_j` forces that oracle to zero. This
works simultaneously for every allowed interpretation.

The oracle promises are feasible because `U_j subseteq U` and `V_j subseteq V`
are monotonically separable. The positive partition gives `A_1`. The product
rectangles are disjoint on their positive coordinate, so their measures add
exactly. The part weights sum to one, proving the final bound. QED.

If a shared guard DAG has `G` nodes, implementing the displayed construction
adds `r` oracle sources, `r` term AND gates, and `r-1` OR gates. Its size is at
most `G+3r-1`, counting sources. Finding a useful partition and guard family is
additional work; the theorem does not produce one from an arbitrary circuit.

## 2. Canonical CLIQUE guards

Let `3<=k<n`, `q=k-1`, and

```text
U = {K_B : B subseteq [n], |B|=k}.
```

Use either the surjective-coloring negative set `V_on` or the nonconstant-
coloring negative set `V_nc` from
[SOURCE_DISTRIBUTION_TRANSFER.md](SOURCE_DISTRIBUTION_TRANSFER.md).

Fix `2<=s<=k`. For each positive clique vertex set `B`, assign the first `s`
vertices in increasing order, denoted `F(B)`. For each used `s`-set `S`, put

```text
U_S = {K_B : F(B)=S},
g_S(x) = AND_{e in binom(S,2)} x_e,
V_S = {v in V : g_S(v)=1}.
```

For a coloring graph, `g_S(v)=1` means the vertices of `S` have pairwise
different colors. The oracle's negative side is therefore a **rainbow** event.

The construction is

```text
D(x,y) = OR_S (g_S(x) AND y_S).
```

The theorem above proves robustness and `A_1`. If `s=k`, every guard is a full
clique certificate and every negative side is empty; one may simply use the
ordinary clique DNF without oracles.

### Why the old anchor substitution does not apply

For a monochromatic-anchor rectangle, an edge inside `S` is one on its positive
side and zero on its negative side, so it can replace the oracle. Here the same
edge is one on **both** promised sides. It cannot replace an oracle required
to be zero on `V_S`. The guard is what rejects negatives outside `V_S`; the
oracle handles negatives that pass the guard.

This observation does not prove that every such oracle is difficult to compute.
It identifies the failed substitution and gives a robust construction with
correctly oriented promises.

For the first prefix `S={1,...,s}`, its positive part is exactly all `k`-cliques
containing `S`. The projection in
[RAINBOW_RECTANGLE_HARDNESS.md](RAINBOW_RECTANGLE_HARDNESS.md) shows that a total
monotone separator for this rectangle yields a separator for the residual
`CLIQUE_{n-s,k-s}` problem. The source lower bound applies when those residual
parameters satisfy its stated regime. This gives a specific obstruction to
replacing that oracle cheaply; it is not a lower bound for every partition
cell or for arbitrary Boolean circuits.

## 3. Positive partition counts and circuit size

With vertex labels `1,...,n`, a used `s`-set `S` has exactly

```text
|U_S| = binom(n-max(S), k-s)
```

positive cliques. It is nonempty exactly when `max(S)<=n-k+s`. Consequently,

```text
r = binom(n-k+s,s) <= binom(n,s),
sum_S |U_S| = binom(n,k).
```

A direct implementation uses at most `binom(s,2)-1` internal AND gates per
guard, one term gate per guard and `r-1` joining OR gates. After sharing input
sources, its size is `O(r*s^2)`, hence also

```text
O(binom(n,s) * s^2).
```

The positive parts are descriptions of oracle promises. Their potentially
exponential cardinality does not mean their membership is computed for free by
the outer circuit; membership computation is deliberately inside the oracle
model. The claimed size counts the outer circuit according to that model.

## 4. Exact locality

Every guard has the same size, so symmetry makes every negative acceptance
probability equal. Since the positive parts partition `U`, union locality is
exactly that common probability, regardless of their unequal positive sizes.

Write `(q)_s=q(q-1)...(q-s+1)`, and take `(q)_s=0` for `s>q`.

### Nonconstant-coloring measure

For `2<=s<=q`, the rainbow event already implies nonconstancy. There are
`(q)_s q^(n-s)` colorings that are injective on `S`. Thus

```text
mu_nc(n,k,s) = (q)_s q^(n-s) / (q^n-q).
```

For `s=k=q+1`, locality is zero.

### Surjective-coloring measure

Let `St(n,q)` denote the Stirling number of the second kind. The total number
of surjective colorings is `q! St(n,q)`. After assigning distinct colors to `S`,
the other `q-s` colors must each occur at least once outside `S`. Inclusion-
exclusion gives the exact numerator

```text
(q)_s * sum_{j=0}^{q-s} (-1)^j binom(q-s,j) (q-j)^(n-s).
```

Divide this by `q! St(n,q)` to obtain `mu_on(n,k,s)`. Again `mu_on=0` when
`s=k`. The formulas count labeled colorings; the induced nonconstant graph
measure is not generally uniform over graphs.

## 5. Locality-size tradeoff in the published regime

For an unconditioned coloring and `s<=q`,

```text
Pr[rainbow on S]
  = (q)_s/q^s
  = product_{i=0}^{s-1} (1-i/q)
  <= exp(-s(s-1)/(2q)).
```

In `5<=k<=n^(1/4)`, the probability that all `q` colors appear is greater than
`1/2`, as proved in the distribution-transfer note. Hence

```text
mu_on < 2 exp(-s(s-1)/(2q)).
```

For `0<epsilon<1`, one sufficient choice is

```text
s = min(k, ceil((1+sqrt(1+8q ln(2/epsilon)))/2)).
```

If the minimum is `k`, locality is zero. Otherwise the displayed bound gives
locality at most `epsilon`. For fixed `epsilon`, the guard size is
`O_epsilon(sqrt(k))`, so the construction has size `n^{O_epsilon(sqrt(k))}`
and satisfies `A_1`. This recovers the cited published upper-bound rate.

As `k` grows, that bound is not polynomial in `n`. A different covering family
can reduce the number of canonical guards, but it cannot simply be assumed to
remove the exponent. See
[CLIQUE_GUARD_COVER_TRADEOFF.md](CLIQUE_GUARD_COVER_TRADEOFF.md) for that separate
counting question.

## 6. Finite verification and limitations

Run `python tools/verify_guard_clo.py`. It constructs actual guard CLOs on small
hard sets, checks the positive partition and `A_1`, checks worst admissible
oracle values on every hard input, and enumerates all allowed pointwise oracle
assignments for the smallest families. It compares exact union locality with
both coloring formulas and checks the node-count accounting.

Each constructed guard DAG is also adapted to the separate complete checker in
`tools/verify_robust_clo.py`. Its exact audit and local certificate verification
must both pass. The surjective cases additionally pass the literal-promise
certificate rule; the nonconstant cases use the general closure rule. These
integration checks retain the independent worst-oracle evaluations above.

The constructor preserves the caller's guard order while deduplicating equal
vertex sets. A mixed-size regression reverses that order: the positive
allocation changes, and locality changes from `19/25` to `3/5`, while both
resulting CLOs remain robust. The constructor rejects negative masks outside
the graph encoding range or with a noninteger type.

The regressions reject an uncovered positive family and show that dropping
guards or replacing the rainbow negative promises with monochromatic ones can
make the circuit accept negatives. An additional arithmetic check selects
guard sizes meeting a small-locality bound; it does not enumerate enormous
circuits in the lower-bound parameter range.

The general construction is justified by the proof above. Finite runs are
implementation checks. No result here transforms unrestricted small circuits
into a polynomial-size guard family, and no unrestricted separation follows.
