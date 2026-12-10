# Literal Repair Certificates Are Rigid on the Source CLIQUE Hard Sets

## Scope and purpose

[ORACLE_FIXING_EXACT_CLEANUP.md](ORACLE_FIXING_EXACT_CLEANUP.md) repairs a fixed
circuit using positive conjunctions and negative disjunctions. This note shows
that, on the source CLIQUE hard sets, the individual useful certificates cannot
be shortened, and a single such certificate cannot repair two distinct hard
inputs on its target side.

The conclusion is about literal conjunctions, literal disjunctions, and the
specified fresh unshared repair formulas. It is not a lower bound on factored
monotone DAGs, repairs reusing internal nodes of a base circuit, or arbitrary
equivalent separators. The proof uses the elementary fact that adding any
missing edge to a complete exactly-`(k-1)`-partite graph creates a `k`-clique.
No novelty or unrestricted lower-bound claim is made.

## 1. Exact hard sets and certificate conventions

Fix `3<=k<n`, let `q=k-1`, and let `N=binom(n,2)` be the number of edge bits.
The hard sets are

```text
U = {K_B : B subseteq [n], |B|=k},
V = {complete q-partite graphs with exactly q nonempty parts}.
```

Vertices outside a positive clique are isolated. The negative set is the one
induced by surjective `q`-colorings in
[Krajicek--Oliveira, Section 2](https://arxiv.org/html/1704.06241v3#S2).
These results are pointwise, so they do not depend on a distribution over the
hard sets and do not require the lower-bound theorem's asymptotic parameter
range.

For an edge set `F`, write

```text
T_F(x) = AND_{e in F} x_e,
L_F(x) = OR_{e in F} x_e.
```

The empty conjunction is one and the empty disjunction is zero. Repeated
literals may be removed, so `F` records distinct positive edge variables.
There are no negated literals or oracle variables in these certificates.

A **safe positive term for u** means `T_F(u)=1` and `T_F(v)=0` for every
`v in V`. A **safe negative clause for v** means `L_F(v)=0` and `L_F(u)=1`
for every `u in U`.

## 2. Every safe positive term contains the whole clique

### Theorem

If `u=K_B in U` and `T_F` is a safe positive term for `u`, then

```text
F = E(K_B).
```

Thus the term has exactly `binom(k,2)` distinct literals.

### Proof

Acceptance of `K_B` first gives `F subseteq E(K_B)`: any edge outside that
clique has value zero there. Suppose an internal edge `{a,b}` is absent from
`F`. Color `a,b` with the same color, and give each of the remaining `k-2`
vertices of `B` a distinct other color. This uses exactly

```text
1+(k-2)=k-1=q
```

colors. Give every vertex outside `B` any one of those colors. All color
classes remain nonempty, so the resulting graph `v` lies in `V`.

Every edge of `K_B` except `{a,b}` is present in `v`. Therefore `F subseteq
E(v)`, and `T_F(v)=1`, contradicting safety. No edge can be omitted.

Conversely, the full clique term accepts `K_B` and rejects every graph in `V`,
since a graph with `k-1` color classes cannot contain a `k`-clique. QED.

The proof supplies a negative witness for every omitted literal. It also proves
the same positive-term rigidity if the negative domain is enlarged to include
complete graphs with fewer than `q` nonempty parts, since the onto witness is
still present.

### One useful term covers only one positive

The full term for `K_B` accepts another pure positive clique `K_C` only if
`E(K_B) subseteq E(K_C)`. These two edge sets have the same cardinality, so
they must coincide, and `B=C`. A term useful on the source positive domain
therefore accepts exactly one of its pure clique inputs.

## 3. Every safe negative clause contains every missing edge

For `v in V`, let `Z(v)` be the set of absent graph edges.

### Theorem

If `L_F` is a safe negative clause for `v`, then

```text
F = Z(v).
```

Its number of distinct literals is `N-|E(v)|`, the sum of `binom(|P|,2)`
over the `q` nonempty color classes `P` of `v`.

### Proof

Rejection of `v` implies `F subseteq Z(v)`. Suppose a missing edge `{a,b}`
is omitted from `F`. Its endpoints lie in the same part of the partition
defining `v`.

Choose `a,b` and one vertex from each of the other `q-1` nonempty parts.
This gives

```text
2+(q-1)=q+1=k
```

vertices, defining a positive clique `u`. Its only edge absent from `v` is
`{a,b}`. Thus

```text
E(u) intersect Z(v) = {{a,b}}.
```

Since `F subseteq Z(v)\{{a,b}}`, the clique has no edge from `F`, so
`L_F(u)=0`, contradicting safety. Every missing edge must occur in the clause.

Conversely, every `k`-clique has two vertices in one of the `q` parts of `v`.
Its edge joining those two vertices belongs to `Z(v)`, so the full clause
accepts every positive and rejects `v`. QED.

Again the proof gives a positive witness for each omitted literal. This is the
usual complete-multipartite clique-saturation argument written in certificate
form.

### One useful clause rejects only one source negative

The full clause on `Z(v)` rejects another negative `w` precisely when
`E(w) subseteq E(v)`. Such containment forces the partition defining `v` to
refine the partition defining `w`. Both have exactly `q` nonempty parts, so
their partitions and graphs coincide. The clause therefore rejects exactly
the source negative `v`.

This argument uses the antichain property of the exactly-`q`-partite domain.
Its graphs need not all have the same number of edges; equal edge counts are
not the reason for this antichain property.

## 4. Standalone safe DNF and CNF repair budgets

Fix `A subseteq U` and `B subseteq V`.

### Positive repair

Suppose a monotone DNF `M` satisfies

```text
M(u)=1 on A,
M(v)=0 on all V.
```

Every term of `M` must reject every negative, since an accepting term would
make the OR accept that negative. Each `u in A` must satisfy some term. By
Section 2 that term is the full clique term for `u` and accepts no other
source positive. Consequently `M` needs at least `|A|` distinct useful terms,
with at least

```text
binom(k,2) * |A|
```

distinct-literal occurrences counted across those terms. The canonical DNF
`OR_{u in A} T_{E(u)}` attains both bounds.

### Negative filter

Suppose a monotone CNF `H` satisfies

```text
H(u)=1 on all U,
H(v)=0 on B.
```

Every clause of `H` must accept every positive. Each `v in B` must falsify
some clause, which Section 3 forces to be the full clause on `Z(v)`. Each
such clause rejects only one source negative. Therefore `H` needs at least
`|B|` distinct useful clauses and at least

```text
sum_{v in B} (N-|E(v)|)
```

literal occurrences. The canonical CNF `AND_{v in B} L_{Z(v)}` attains these
bounds.

### Exact unshared gate convention

Suppose each term or clause is a fresh binary tree of its literals. Ordinary
input sources may be shared, but internal term/clause computations are not
shared or reused from the base circuit. A nonempty conjunction with `a`
distinct literals requires at least `a-1` AND gates; joining it into the base
output with OR adds one. Dually a clause with `b` literals costs `b-1` OR
gates plus one joining AND.

Thus, for the independently safe repairs just specified, the canonical
construction's internal-gate budget

```text
binom(k,2)*|A| + sum_{v in B}(N-|E(v)|)
```

is exact in this unshared model. Empty repair sides cost zero. This is the
gate-cost expression minimized by the rectangle-cover certificate in the
exact-cleanup note, for prescribed certified exceptions.

**Limits of the conclusion.** Factoring common subexpressions, sharing
internal gates, reusing gates of the base circuit, propagating constants, or
choosing a different equivalent circuit can reduce cost. Also, if a positive
repair is allowed to introduce false positives that a later negative filter
removes, it need not be independently safe on all `V`; the DNF argument above
then does not apply. This note is not a lower bound for all jointly designed
two-stage repairs.

## 5. Why exactly q nonempty negative parts matters

Take `n=5,k=4,q=3`. Let `v` be the complete bipartite graph with parts

```text
{0,1}, {2,3,4}.
```

It lies in the nonconstant three-coloring domain but not the surjective domain.
Its missing edges are

```text
{0,1}, {2,3}, {2,4}, {3,4}.
```

The shorter clause

```text
x_{2,3} OR x_{2,4} OR x_{3,4}
```

rejects `v` and accepts every pure four-clique: any four vertices include at
least two of `{2,3,4}`. Thus omitting the literal for `{0,1}` does not violate
safety on positives.

The same clause also rejects the source negative with three parts
`{0},{1},{2,3,4}`. One clause can therefore reject two different negatives in
the larger domain. The exactly-`q` clause rigidity remains valid at retained
source negatives, but must not be asserted for every additional negative.

## 6. Finite verification

Run `python tools/verify_clique_repair_rigidity.py`. The verifier uses six
source domains:

```text
(n,k)=(4,3),(5,3),(5,4),(6,3),(6,4),(6,5).
```

It independently enumerates the onto negative graphs, every conjunction support
that could be true at each positive, and every clause support that could be
false at each negative. It checks the explicit opposite-side witness for every
omitted literal and verifies that canonical certificates have exactly one
target hard input.

| Finite check | Count |
|---|---:|
| Positive target/support pairs | 7,696 |
| Negative target/support pairs | 11,748 |
| Constructed negative witnesses for omitted positive literals | 282 |
| Constructed positive witnesses for omitted negative literals | 898 |
| All positive-DNF and negative-CNF repair families at `n=4,k=3` | 144 |
| Internal gates checked across those direct repair constructions | 1,248 |
| Non-onto rigidity counterexample | 1 |
| Invalid omission-witness requests rejected | 3 |

The support counts are target/support pairs; the same literal set can occur
under more than one target. The finite tests validate the reference witness
constructions and formulas. The all-parameter statements follow from the
proofs above, and do not establish a lower bound for arbitrary shared DAGs or
the unrestricted representation step.
