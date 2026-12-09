# Fixing Local Oracles Gives a Certified Monotone Approximation

## Status and dependencies

This note turns a supplied robust circuit with local oracles into an ordinary
monotone circuit by assigning constants to its oracle inputs. It proves an
explicit distributional error bound, preserves the circuit DAG and its size,
and gives an exact finite algorithm for the best rectangle-only error
certificate of this form.

The argument combines the extremal-oracle characterization in
[ROBUST_CLO_CHARACTERIZATION.md](ROBUST_CLO_CHARACTERIZATION.md) with the weighted
bipartite vertex-cover theorem in
[RECTANGLE_VERTEX_COVER.md](RECTANGLE_VERTEX_COVER.md). It is a self-contained
application of those principles, with no claim of a new unrestricted circuit
lower bound or of novelty for the underlying minimum-cut method.

The source CLIQUE antichain setting is the one used by Krajicek--Oliveira in
[Section 2](https://arxiv.org/html/1704.06241v3#S2). No positive-overlap assumption
`A_d` is required for the theorem below. The quantitative dependence is instead
on the number of oracle rectangles and their union measure.

## 1. Model and error convention

Let `U,V subseteq {0,1}^N` be finite hard sides with no `u in U,v in V` satisfying
`u<=v`. For the first theorem, assume that `U` and `V` are each antichains under
coordinatewise order. Their union need not be an antichain: a negative may lie
below a positive.

Let `p` and `q` be probability distributions on `U` and `V`. Points of zero
probability may still belong to the hard domains. Let

```text
R_j = U_j x V_j,  j=1,...,R,
E = union_j R_j,
mu = (p x q)(E).
```

Let `D(x,y_1,...,y_R)` be a supplied monotone AND/OR DAG, with ordinary input
leaves, constants, and local-oracle inputs. Its robustness is with respect to
these exact promise rectangles, as defined in the robustness characterization.

For an ordinary monotone circuit `C`, define the **sum** of the two conditional
error probabilities by

```text
err(C) = Pr_{u~p}[C(u)=0] + Pr_{v~q}[C(v)=1].
```

This is not the average of those probabilities. If positives and negatives are
sampled with probability one half each, the ordinary classification error is
`err(C)/2`.

## 2. Constant-fixing theorem

### Theorem

There is a bit vector `c in {0,1}^R` such that the ordinary monotone circuit

```text
C(x) = D(x,c)
```

has no more nodes than `D` and satisfies

```text
err(C) <= tau <= min(1, sqrt(R*mu)),
```

where `tau` is the minimum weighted vertex-cover cost

```text
tau = min { p(A)+q(B) :
            A subseteq U, B subseteq V,
            E subseteq (A x V) union (U x B) }.
```

When `R=0`, both `mu` and `tau` are zero and the supplied circuit is already an
exact ordinary monotone separator.

### Proof

Choose a minimum cover `(A,B)`. For every rectangle, at least one entire side is
covered:

```text
U_j subseteq A  or  V_j subseteq B.
```

Otherwise there would be a point `u in U_j\A` and a point `v in V_j\B`, leaving
the edge `(u,v)` uncovered. Assign constants by

```text
c_j = 0 if U_j subseteq A;
c_j = 1 otherwise.
```

Whenever `c_j=1`, the covering property implies `V_j subseteq B`. Empty promise
sides cause no problem; an empty positive side is contained in `A` and receives
constant zero.

On antichain hard sides the extremal values are

```text
lo_j(u) = 1[u in U_j]       for u in U,
hi_j(v) = 1[v notin V_j]    for v in V.
```

For a positive `u outside A`, a zero constant cannot replace an oracle whose
lower value is one. Therefore `c>=lo(u)` coordinatewise, and monotonicity in the
oracle inputs gives

```text
D(u,c) >= D(u,lo(u)) = 1.
```

For a negative `v outside B`, a one constant cannot replace an oracle whose
upper value is zero. Thus `c<=hi(v)`, giving

```text
D(v,c) <= D(v,hi(v)) = 0.
```

The equalities use robustness of the supplied CLO. Consequently,

```text
{u in U : C(u)=0} subseteq A,
{v in V : C(v)=1} subseteq B,
```

so `err(C)<=p(A)+q(B)=tau`. The rectangle-cover theorem gives
`tau<=min(1,sqrt(R*mu))`.

Replace each oracle source node by one constant node in place, retaining all
node indices and shared edges. This produces an ordinary monotone DAG with
exactly the same number of nodes. Constants may subsequently be propagated and
unused nodes removed, decreasing size. This proves the size assertion. QED.

The constants generally do **not** define an admissible interpretation on all
original promise sets. Their use is justified by the pointwise extremal
inequalities outside the certified exception sets. The theorem does not assume
that a promise-violating constant is an admissible oracle.

## 3. What the minimum cut optimizes

For any proposed constant vector, define its guaranteed exception sets

```text
A_c = union_{j:c_j=0} U_j,
B_c = union_{j:c_j=1} V_j.
```

The proof above gives error containment in these sets. They cover every edge of
`E`, so

```text
p(A_c)+q(B_c) >= tau.
```

Conversely, orienting a minimum cover as above gives `A_c subseteq A` and
`B_c subseteq B`, so this cost is at most `tau`. Hence

```text
min_c [p(A_c)+q(B_c)] = tau.
```

This is the exact optimum of the **rectangle-only sandwich certificate**. It is
not necessarily the minimum actual error of `D(x,c)`: the graph-input part of
the DAG can make it correct even where the sandwich certificate permits an
error.

For example, let `U={01}`, `V={10}`, let one oracle have the full rectangle
`U x V`, and let the circuit output the input bit that is one on `01`. The
oracle may be present as an unused source. Every constant assignment gives an
exact ordinary separator, although the minimum rectangle-cover cost is one.
Removing the unused oracle makes the difference still more explicit. The
verifier includes this case and never identifies cover cost with actual error
without checking that equality separately.

[ORACLE_FIXING_OPTIMIZATION_COMPLEXITY.md](ORACLE_FIXING_OPTIMIZATION_COMPLEXITY.md)
sharpens this distinction: deciding whether constants achieve a supplied exact
rational threshold for **actual** error is NP-complete on explicitly listed
robust CLOs, even with uniform measures, a hard union of distinct unit vectors,
and `A_1`. A Vertex Cover reduction gives certificate cost `2/9` and actual
optimum `1/9` on its smallest displayed gap example. This is an optimization
problem for the supplied DAG; the constructed hard sets also have an easy
different exact separator. The polynomial minimum-cut certificate algorithm
above remains valid.

## 4. Finite measures and general hard domains

### Unnormalized measures

The same proof works for arbitrary finite nonnegative measures, with totals

```text
P = sum_{u in U} p(u),   Q = sum_{v in V} q(v).
```

Now `mu` denotes product mass rather than a normalized probability. The bound
is

```text
weighted_error(C) <= tau <= min(P,Q,sqrt(R*mu)).
```

No normalization is performed by the implementation. This matters when a source
argument restricts a probability measure to a retained domain: its mass should
remain the retained mass, not silently become one. Zero weights and zero total
mass are permitted; the robust circuit still has to separate its listed hard
sets.

### Forced closures on non-antichain domains

For general hard sets, replace literal promise sides in the covering argument
by the exact forced-value sets

```text
Uhat_j = {u in U : exists a in U_j with a<=u},
Vhat_j = {v in V : exists b in V_j with v<=b}.
```

These are precisely the points where `lo_j(u)=1` or `hi_j(v)=0`. Covering their
rectangle union gives the same sandwich proof. If its product mass is `muhat`,
then

```text
weighted_error(C) <= min(P,Q,sqrt(R*muhat)).
```

The original rectangles continue to define the original CLO locality `mu`.
The value `muhat` is a separate parameter for this approximation theorem; it
can be much larger. The implementation reports both quantities. See
[ORACLE_CLOSURE_LOCALITY.md](ORACLE_CLOSURE_LOCALITY.md) for the quantitative gap
and for transfer back to the repository's nonconstant-coloring domain.

## 5. Sharpness for fixing the supplied DAG

Fix an integer `R>=1` and `0<=epsilon<=1`. Use `R+1` selector bits and two marker
bits. Let `e_j` denote the selector vector with only coordinate `j` equal to one.
For `j=0,...,R`, define

```text
u_j = (e_j,1,0),
v_j = (e_j,0,1).
```

All these vectors have Hamming weight two, so their entire union is an
antichain. The positive and negative hard sides are monotonically separable by
the first marker bit, denoted `z`.

For `j>=1`, give oracle `y_j` the singleton rectangle `{u_j} x {v_j}`. The outer
circuit is

```text
D(x,y) = (x_0 AND z) OR OR_{j=1}^R (x_j AND y_j).
```

This CLO is robust. On a paired positive `u_j`, only its selector term is
active and its oracle is forced to one. On the paired negative `v_j`, that
same oracle is forced to zero. The `j=0` positive and negative are handled by
the marker guard without an oracle.

Give each paired point mass `epsilon/R` on its corresponding hard side, and
give each `j=0` point the remaining mass `1-epsilon`. The rectangles are disjoint,
so

```text
mu = R*(epsilon/R)^2 = epsilon^2/R.
```

For any fixed constants, the output on both `u_j` and `v_j` is `c_j`. Exactly
one point in each pair is misclassified, giving

```text
err(D(x,c)) = R*(epsilon/R) = epsilon = sqrt(R*mu).
```

Thus the numerical bound is attained for every constant assignment of this
supplied DAG. The minimum rectangle-cover certificate also equals `epsilon`.

This is **not** a lower bound on the best ordinary monotone representation:
the one-input circuit `C(x)=z` separates the entire hard domain exactly. The
example distinguishes optimal fixing of a particular outer DAG from finding a
different circuit for the same hard problem.

At `epsilon=0`, weighted error is zero while the zero-mass paired points can
still be misclassified. This is why weighted zero error implies pointwise
separation only under a full-support measure.

## 6. Conditional consequences and limitations

### Zero locality with full support

On antichain hard sides with positive weight at every hard point, `mu=0` gives
an exact ordinary monotone separator of no larger size. The error certificate
has zero mass and therefore contains no misclassified hard point. With zero
weights allowed, the conclusion is only zero weighted error.

In fact, this full-support zero-locality conclusion needs no antichain
assumption. Every promise rectangle then has an empty side. Choose constant zero
when its positive side is empty, and constant one otherwise, when its negative
side must be empty. Each constant is globally admissible, so robustness gives
exact separation immediately. The API's closure mode handles the general
domain as well; closing an empty side leaves it empty.

### A distributional hardness consequence

Fix the hard domains, probability measures and a circuit-size bound `s`, with
constants included in the ordinary monotone model. Suppose every ordinary
monotone circuit of size at most `s` has total conditional error at least
`epsilon>0`. Then every robust CLO of size at most `s`, on separately antichain
hard sides, satisfies

```text
R*mu >= epsilon^2.
```

Indeed, the constructed ordinary circuit has size at most `s`, so its error is
both at least `epsilon` and at most `sqrt(R*mu)`.

Unused oracle variables may be discarded. The number of remaining distinct
oracle inputs is at most the node count `s`, and deleting rectangles cannot
increase locality. Hence the same hypothesis also implies

```text
s*mu >= epsilon^2.
```

This corollary is conditional on the stated **distributional** monotone lower
bound. An exact-separation lower bound alone does not supply that hypothesis.

The approximation theorem is informative when `R*mu` is small. Constant small
locality and a large oracle family can give only the trivial total-error bound
one. The published guard construction has superpolynomially many terms in the
growing hard regime, so this argument does not make it an exact polynomial-size
ordinary separator.

Nothing here transforms unrestricted circuits into robust CLOs. Even a small
approximation error is separate from exact pointwise separation. The central
unrestricted representation implication remains open.

### Concrete source-domain consequence

The distributional premise in Section 6 is now available for the source
CLIQUE measures in
[SOURCE_DISTRIBUTIONAL_MONOTONE_BOUND.md](SOURCE_DISTRIBUTIONAL_MONOTONE_BOUND.md).
For `n>=2^256`, `5<=k<=n^(1/4)` and ordinary monotone size at most
`n^(floor(sqrt(k))/16)`, total conditional error is at least `1/4`. It follows
that a robust source CLO in that size regime has minimum-cover cost at least
`1/4` and `R*mu>=1/16`, with no `A_d` assumption. This uses a proved
distributional corollary of the directional approximation method, rather than
inferring average-case hardness directly from exact separation.

On the repository's nonconstant-coloring domain, the same note uses the
existing admissible-oracle extension to restrict to the source measure. With
`r_ret=Pr[onto given nonconstant]`, it obtains the necessary bounds
`R*mu_nc>=r_ret/16` and `s*mu_nc>=r_ret/16` in the same size and parameter
range. The ordinary full-domain error lower bound is `r_ret/4`; the stronger
linear retained-mass factor in the locality bound comes from restricting the
robust CLO before applying the source theorem.

The conclusion is specific to its hard measures. The
[tagged small-base construction](TAGGED_SMALL_BASE_CLEANUP_BARRIER.md) has one
oracle and exponentially small locality on different uniform hard sets, while
exact monotone separation remains hard. The original source-distribution
hypothesis cannot be dropped.

## 7. Implementation and finite verification

`tools/verify_oracle_fixing.py` exports:

- `fix_oracles(circuit, constants)`, preserving node count and returning an
  ordinary `verify_robust_clo.Circuit`;
- `forced_closures(U,V,rectangles)`, for exact forced-value sets;
- `approximate_by_constants(circuit,p,q,rectangles,close_promises=False)`, which
  audits robustness, computes a minimum cover, chooses constants, and reports
  the fixed DAG, cover certificate, exact error sets and weighted error masses.

The default mode checks that the hard sides are separately antichains. Closure
mode audits the original promises and uses their forced closures only for the
cover. All weights must be nonnegative integers or `Fraction` objects; they may
be unnormalized. Floating-point weights are rejected to keep the certificate
exact.

The algorithm is polynomial in the explicitly listed finite domains, promise
sets, DAG and rational weight encoding, using the minimum-cut implementation in
the geometry note. CLIQUE hard sets and promise descriptions can be exponentially
large in a succinct input, so this is not a polynomial-time circuit compiler in
that input size.

Run `python tools/verify_oracle_fixing.py`. The suite checks:

- 16 sharp fixed-skeleton examples with all 120 constant assignments;
- six actual surjective CLIQUE guard DAGs with all 1,096 constant assignments;
- exact agreement of minimum-cover cost with the best sandwich-certificate
  cost over all constants;
- containment of actual error sets, unchanged node counts, and complete removal
  of oracle nodes;
- seven boundary/scope regression checks, including ignored oracles, comparable
  cross-domain points, no-oracle circuits, closure-dependent domains,
  nonrobust candidates and inexact measures.

These are finite implementation checks. The general guarantee follows from the
proof above and the rectangle-cover theorem.
