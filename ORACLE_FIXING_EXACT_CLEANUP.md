# Exact Monotone Cleanup with an Explicit Minimum-Cut Cost

## Scope

[ORACLE_FIXING_SIMULATION.md](ORACLE_FIXING_SIMULATION.md) fixes every local
oracle to a constant and controls the resulting errors by a vertex cover of the
forced-promise rectangles. This note removes those errors with explicit ordinary
monotone terms and clauses. A weighted minimum cut selects the constants and a
repair certificate of minimum cost within this construction.

The result is an exact simulation with a stated overhead. That overhead can be
exponential in the succinct input parameters. Neither the minimum-cut optimum
nor the repair cost is a lower bound on the best equivalent ordinary circuit.
The construction is an elementary consequence of monotone separation and the
rectangle-cover lemma; no novelty or unrestricted lower-bound claim is made.

## 1. Model and the weighted repair problem

Let nonempty finite hard sets `U,V subseteq {0,1}^N` satisfy

```text
no u in U and v in V have u <= v.
```

Let `D(x,y)` be a robust monotone CLO on these hard sets with `R` oracle
promises `U_j x V_j`. Its supplied DAG has `s` nodes, counting graph-input,
oracle-input, constant, and binary AND/OR nodes.

For general hard domains use the forced-value sets

```text
Uhat_j = {u in U : some a in U_j satisfies a <= u},
Vhat_j = {v in V : some b in V_j satisfies v <= b}.
```

These are the closure guarantees proved in
[ROBUST_CLO_CHARACTERIZATION.md](ROBUST_CLO_CHARACTERIZATION.md). If each hard
side is an antichain, including the source's surjective CLIQUE hard sets, the
closures equal the original promise sides.

Write `Gamma=union_j Uhat_j x Vhat_j`. Give each positive and negative vertex
the integer costs

```text
a(u) = |u|,
b(v) = N-|v|,
```

where `|x|` is the number of one bits. These costs are positive: a positive
zero vector or a negative all-one vector would violate separation because both
hard sides are nonempty.

Define

```text
tau_cost = min [sum_{u in A} |u| + sum_{v in B} (N-|v|)],
```

over `A subseteq U,B subseteq V` covering every edge of `Gamma`. The exact
minimum is computed by the finite weighted-cut algorithm in
[RECTANGLE_VERTEX_COVER.md](RECTANGLE_VERTEX_COVER.md). These are gate-cost
weights, not probability weights, and they are never normalized.

## 2. Fixing the oracle sources

For any cover `(A,B)` of `Gamma`, every rectangle has at least one whole side
inside the cover. Otherwise an omitted positive and an omitted negative from
that rectangle would form an uncovered edge. Choose

```text
c_j=0 if Uhat_j subseteq A;
c_j=1 otherwise, in which case Vhat_j subseteq B.
```

Replace each oracle-input node by its constant `c_j`, retaining all other nodes
and shared edges, to obtain the ordinary monotone circuit `C(x)=D(x,c)`. The
node count is unchanged. The extremal-oracle sandwich proves

```text
C(u)=1 for every u in U\A,
C(v)=0 for every v in V\B.
```

This implication needs robust correctness of the supplied CLO. A cover of some
error relation belonging to an unrestricted circuit does not supply it.

## 3. Positive terms and negative clauses repair exactly

For each `u in A`, define the monotone term

```text
T_u(x) = AND_{i:u_i=1} x_i.
```

It accepts `u`. It rejects every `v in V`, because `u not<= v` guarantees a
one bit of `u` absent from `v`.

For each `v in B`, define the monotone clause

```text
L_v(x) = OR_{i:v_i=0} x_i.
```

It rejects `v`. It accepts every `u in U` by the same separation property.
Consequently the ordinary monotone circuit

```text
C_exact(x) = (C(x) OR OR_{u in A} T_u(x)) AND AND_{v in B} L_v(x)
```

separates every point of `U,V`.

### Proof

At a positive, all negative-repair clauses equal one. If the positive lies in
`A`, its own term accepts it; otherwise `C` already accepts it. At a negative,
all positive-repair terms equal zero. If the negative lies in `B`, its own
clause rejects it; otherwise `C` already rejects it. This proves exact
separation, without a distributional exception. QED.

### Exact direct-construction accounting

Reuse every existing graph-input source and add any missing sources needed by
the repairs; at most `N` sources are added. For each positive term, forming its
nonempty conjunction and OR-ing it into the current output costs

```text
(|u|-1)+1 = |u|
```

internal binary gates. After all positive terms are added, form each negative
clause and AND it into the output, at cost

```text
(N-|v|-1)+1 = N-|v|.
```

No gates are added for an empty repair side. Hence a minimum-cost cover yields

```text
size(C_exact) <= s + N + tau_cost.
```

More precisely, the implementation adds exactly `tau_cost` internal gates and
exactly the number of missing graph-input sources it uses. If all required
sources already exist, the additive `N` disappears. Further simplification or
factoring might improve the result; the theorem concerns this explicit DAG.

## 4. A weighted density bound and what it means

Set

```text
nu_cost = sum_{(u,v) in Gamma} |u| (N-|v|).
```

The arbitrary-measure rectangle lemma gives

```text
tau_cost <= min(sum_U |u|, sum_V (N-|v|), sqrt(R*nu_cost)).
```

On the surjective CLIQUE hard sets, let `M=|U|`, `L=|V|`, and
`c=binom(k,2)`. Both source graph measures are uniform; every positive has
`c` one bits. If the original union locality is `mu`, then

```text
nu_cost <= c*N*M*L*mu,
size(C_exact) <= s+N+sqrt(R*c*N*M*L*mu).
```

The large factors `M,L` are necessary in this bound. Low probability mass does
not by itself give polynomially many repairs. General nonuniform distributions
must use the actual gate-cost measure; a probability mass must not silently be
substituted for `nu_cost`.

### Conditional transfer of an exact lower bound

If every ordinary monotone separator of `U,V` has at least `L_min` nodes, then
every supplied robust CLO to which this construction applies satisfies

```text
s+N+tau_cost >= L_min.
```

When `L_min>s+N`, it follows that

```text
tau_cost >= L_min-s-N,
R*nu_cost >= (L_min-s-N)^2.
```

This uses an exact lower bound only. It does not assume that an exact
separation theorem automatically supplies a lower bound against circuits with
small distributional error. The latter would be a different hypothesis in the
approximation corollary of the simulation note.

The published ordinary monotone CLIQUE lower bound follows from
[Krajicek--Oliveira, Theorem 2](https://arxiv.org/html/1704.06241v3) by using no
oracles. Its hypotheses and parameter range still apply. This note does not
derive a small value of `tau_cost` from an unrestricted small circuit.

## 5. A mixed repair example

Use four-bit strings written as `x_3 x_2 x_1 x_0`:

```text
U={0001,1110}, V={1000,0110},
U_1={0001}, V_1={1000},
U_2={1110}, V_2={0110}.
```

Both hard sides are antichains, and no positive lies below a negative. The CLO

```text
D=(x_0 AND y_1) OR (x_1 AND x_2 AND y_2)
```

is robust. Its minimum repair-cost cover is

```text
A={0001}, B={0110}, tau_cost=1+2=3.
```

Taking all positives would cost four; taking all negatives would cost five.
The selected constants are `c_1=0,c_2=1`, so `C=x_1 AND x_2` makes precisely
one error on each side. The exact correction is

```text
((x_1 AND x_2) OR x_0) AND (x_0 OR x_3).
```

The supplied nine-node DAG lacks the `x_3` source. The implementation adds
three internal gates and one input node, producing a thirteen-node exact
separator. This illustrates a mixed cut improving the displayed repair budget;
it is not a claim of globally minimum circuit size.

## 6. Verification and remaining obligation

`tools/verify_oracle_cleanup.py` constructs the repaired DAG, audits exact
separation, checks the direct gate and source counts, and compares the mixed
example against its displayed function on all sixteen cube inputs. It also
exercises actual guard CLOs, general comparable hard sets, and the small-
original-promise closure examples from
[ORACLE_CLOSURE_LOCALITY.md](ORACLE_CLOSURE_LOCALITY.md).

The algorithm is polynomial in explicitly listed hard sets, promises and DAG
nodes. Those lists can be exponentially large. A polynomial-size unrestricted
representation theorem, or an independently proved polynomial repair budget,
is still required before this exact cleanup contributes an unrestricted
separation.

## 7. What is known about the repair budget

Three follow-up results delimit what this cost does and does not measure.

- [Literal certificate rigidity](CLIQUE_REPAIR_CERTIFICATE_RIGIDITY.md) proves
  that a safe term on a pure CLIQUE positive needs every clique edge, and a
  safe clause on an exactly-`(k-1)`-partite negative needs every missing edge.
  Each useful certificate serves only one target. The direct budget is exact
  for the specified fresh unshared, independently safe repair trees.
- [Shared threshold repair](SHARED_THRESHOLD_REPAIR.md) gives a polynomial-size
  robust one-oracle CLO with exponentially small locality and exponentially
  large `tau_cost`, yet a polynomial-size shared exact repair. Individual
  certificates are rigid in that example too. Thus large literal-cut cost
  cannot by itself lower-bound an arbitrary shared repair circuit.
- [Rare negative-filter hardness](MONOCHROMATIC_NEGATIVE_CLEANUP_HARDNESS.md)
  uses a CLIQUE vertex-duplication projection to prove that a particular tiny
  negative family requires a large standalone monotone filter accepting all
  positives, even with arbitrary DAG sharing. The earlier rainbow projection
  also gives rare positive families with hard universally safe corrections.
  These statements do not assume a cheap base circuit making exactly those
  errors and therefore do not settle the supplied-small-base repair problem.

A small value of `tau_cost` is a sufficient exact-simulation budget. A more
compact shared repair can also suffice. Neither follows automatically from
small probability mass, and a large value of this particular cut is not a
general impossibility certificate.

## 8. Cleanup from an already-small base

The next checkpoint supplies distinct answers with their exact hypotheses:

- [Tagged hard slices](TAGGED_SMALL_BASE_CLEANUP_BARRIER.md) refute a generic
  small-base theorem: a one-node ordinary base has exponentially small error
  on uniform antichain hard sides, while every exact monotone separator
  inherits the original CLIQUE hardness. This changes the hard domain.
- [One-sided symmetry](ONE_SIDED_SYMMETRY_CLEANUP.md) gives an exact repair
  when a base rejects all negatives and accepts a noticeable fraction of a
  positive-transitive domain. OR-ing suitably permuted copies preserves
  soundness and covers every positive.
- [Orbitwise amplification](ORBITWISE_SYMMETRY_AMPLIFICATION.md) handles a
  two-sided base when its positive acceptance exceeds acceptance on every
  negative orbit by a useful gap. A threshold of relabeled copies is exact.
  Small global error alone does not imply this orbitwise hypothesis.
- [The source distributional bound](SOURCE_DISTRIBUTIONAL_MONOTONE_BOUND.md)
  excludes an ordinary monotone base with total error below `1/4` and size at
  most `n^(floor(sqrt(k))/16)` on the source measures for `n>=2^256` and
  `5<=k<=n^(1/4)`. The finite quantitative formula is stated separately.

The symmetry constructions first give nonuniform circuit existence; finding
and validating the relabelings on succinctly specified huge hard sets is not
claimed to be an efficient unrestricted-circuit compiler. All these results
concern ordinary monotone bases. They do not supply such a base from a circuit
with arbitrary negations.
