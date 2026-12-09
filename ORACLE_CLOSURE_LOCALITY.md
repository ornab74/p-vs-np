# Forced Oracle Closures and Approximation on the Original Coloring Domain

## Scope

[ORACLE_FIXING_SIMULATION.md](ORACLE_FIXING_SIMULATION.md) proves that a supplied
robust monotone CLO with `R` oracle rectangles can be made into an ordinary
monotone circuit by fixing its oracle inputs to constants. On hard sides that
are separately antichains, the total error is at most

```text
min(1, sqrt(R * mu)),
```

where `mu` is the rectangle union's product measure and total error means the
positive false-negative probability plus the negative false-positive
probability. The bound is obtained from an exact weighted vertex cover, not
from enumerating all oracle interpretations.

This note explains the necessary domain qualification, gives an exponential
counterexample when it is omitted, and proves two ways to obtain an
approximation on the repository's larger nonconstant-coloring domain. The
second method keeps the source negative measure unnormalized and avoids an
unnecessary loss from dividing by the conditioning probability.

These are statements about fixing a supplied robust representation. They do
not construct that representation from an unrestricted circuit, and they do
not establish unrestricted circuit hardness.

## 1. Forced-value closures change measured locality

Let `U,V subseteq {0,1}^N` be finite, monotonically separable hard sets. For each
oracle promise `U_j x V_j`, define

```text
Uhat_j = {u in U : some a in U_j satisfies a <= u},
Vhat_j = {v in V : some b in V_j satisfies v <= b}.
```

The upward closure is taken only within `U`; the downward closure is taken only
within `V`. Write

```text
E    = union_j (U_j x V_j),
Ehat = union_j (Uhat_j x Vhat_j),
mu   = Pr[E],
muhat = Pr[Ehat]
```

under the named product distribution. In particular, `mu<=muhat`.

The original and closed promise families admit exactly the same monotone
oracle functions. Any function satisfying the original positive promises must
also accept `Uhat_j` by monotonicity, and any function rejecting the original
negative promises must reject `Vhat_j`. The converse follows because the
original sides are subsets of their closures.

Thus robust correctness is unchanged by writing the closed promises. Their
measured locality, however, can be much larger. These are different
presentations of the same allowed oracle functions. Locality is a parameter
of the designated promise rectangles, not an invariant of that semantic family.

### General-domain fixing theorem

For a supplied robust CLO on these general domains, there is a constant
assignment to its oracle inputs such that the resulting ordinary monotone
circuit, with no size increase, has total error at most

```text
min(1, sqrt(R * muhat)).
```

Apply the weighted-cover theorem to the forced-value rectangles. Outside the
chosen positive cover, the constants dominate the least admissible oracle
values. Outside the negative cover, they are dominated by the greatest
admissible values. The robustness sandwich from
[ROBUST_CLO_CHARACTERIZATION.md](ROBUST_CLO_CHARACTERIZATION.md) gives the
claimed error sets. This is the closure-mode version of the fixing proof.

The cap at one is always available: setting every oracle to zero rejects every
negative hard input, because every least admissible oracle is zero on `V`.
Alternatively, setting every oracle to one accepts every positive hard input.

On separately antichain hard sides, `Uhat_j=U_j` and `Vhat_j=V_j`. The original
locality then suffices. In general it must not silently replace `muhat`.

## 2. An exponential closure gap with one oracle

Fix `N>=1`, and let the distinguished coordinate be `x_0`. Take

```text
U = {x : x_0=1},
V = {x : x_0=0},
p = (1,0,...,0),
q = (0,1,...,1),
U_1 = {p},
V_1 = {q}.
```

Use the uniform distribution on each hard side. These hard sides are
monotonically separable, and both have `2^(N-1)` points. The designated
singleton rectangle has locality

```text
mu = 4^(-(N-1)).
```

Every admissible total monotone oracle is the function `f(x)=x_0`:

- If `x_0=1`, then `p<=x`, so `f(x)>=f(p)=1`.
- If `x_0=0`, then `x<=q`, so `f(x)<=f(q)=0`.

Consequently the one-node outer circuit `D=y_1` is robust. Its forced closures
are `Uhat_1=U` and `Vhat_1=V`, so

```text
muhat=1.
```

Fixing its only oracle to zero rejects every positive; fixing it to one accepts
every negative. Either constant assignment has total error exactly one.
For `N>=2`, this contradicts the incorrectly unqualified estimate
`sqrt(R*mu)=2^(-(N-1))` with `R=1`.

The two equivalent promise presentations have localities differing by the
factor `4^(N-1)`. This counterexample also shows why closure handling is a
substantive requirement in a constant-fixing API.

There is no hardness claim for the underlying function: the different ordinary
monotone circuit `C=x_0` separates the hard sets exactly with one input node.
The example concerns fixing the supplied one-oracle DAG and the parameter used
to certify its resulting error.

## 3. The two CLIQUE coloring domains

Assume `3<=k<n`, put `q=k-1`, and let `U` contain the pure `k`-clique graphs.
Let `V_nc` contain complete multipartite graphs generated by nonconstant
`q`-colorings, and `V_on` those generated by surjective `q`-colorings. Thus

```text
V_on subseteq V_nc,
V_omit = V_nc \ V_on.
```

The negative distribution is induced by uniformly chosen labeled colorings.
It is generally not uniform over `V_nc`: a graph with `j` nonempty parts has
`(q)_j` coloring labels. All probability calculations below use those induced
graph weights.

Write

```text
r = Pr[surjective | nonconstant]
  = q! StirlingSecond(n,q) / (q^n-q),
delta = 1-r = Pr[V_omit | nonconstant].
```

Here `r>0`. The exact counts, the source's distribution choice, and robust
oracle extension are proved in
[SOURCE_DISTRIBUTION_TRANSFER.md](SOURCE_DISTRIBUTION_TRANSFER.md), following
Krajicek--Oliveira's [source model](https://arxiv.org/html/1704.06241v3#S2).
The approximation arguments below are consequences of that model and the
weighted-cover theorem; they are not additional assumptions about random
colorings.

### Maximal retained negatives

Every `v in V_on` is maximal within `V_nc` under edge inclusion. Indeed, if
`v<=b`, the partition defining `b` refines the partition defining `v`. The
latter has `q` nonempty parts, while the former has at most `q`. Refinement
therefore forces equal partitions and `b=v`.

It follows for every negative promise that

```text
Vhat_j intersect V_on = V_j intersect V_on.
```

The positive cliques form an antichain, so `Uhat_j=U_j`. Forced closure can
therefore add pairs only above omitted negative inputs, even when the original
rectangles overlap.

## 4. A union bound on the actual closure increase

Let `mu_nc` be original locality under the nonconstant product distribution,
`muhat_nc` the forced-closure locality under that same distribution, and

```text
mu_retained = Pr_nc[E intersect (U x V_on)] = r * mu_on,
kappa = Pr_U[union_j U_j].
```

Then

```text
mu_nc <= muhat_nc
       <= mu_retained + kappa*delta
       <= mu_nc + kappa*delta
       <= mu_nc + delta.
```

### Proof

On `U x V_on`, the original and forced-closure unions coincide. Their measure
there is exactly `mu_retained`. On the omitted domain, every closed rectangle
still has its positive side inside `union_j U_j`, because positive closure adds
nothing. This part of the closed union is contained in

```text
(union_j U_j) x V_omit,
```

whose product measure is `kappa*delta`. Adding these two disjoint negative
regions proves the first upper bound. The remaining bounds follow from
`mu_retained<=mu_nc` and `kappa<=1`. QED.

This is an inequality for the rectangle **union**. It requires neither
independence among rectangles nor an overlap condition `A_d`, and incurs no
extra factor of `R` or `d`.

The added-mass budget can be attained: the single rectangle `U x V_on` has
original measure `r`, and its downward closure is `U x V_nc`, of measure one.
Every partition into fewer than `q` nonempty parts can be refined into exactly
`q` parts, since `n>=q`. Its closure increase is exactly `delta`.

The general closure-mode fixing theorem now gives an ordinary circuit with

```text
error_nc <= min(1, sqrt(R * muhat_nc))
         <= min(1, sqrt(R * (mu_nc+kappa*delta))).
```

## 5. A sharper transfer using a subprobability measure

There is another construction that can have a better certified bound. Restrict
the promises to `U_j x (V_j intersect V_on)`, and apply the antichain fixing
theorem on `U union V_on`.

### Why robustness survives this restriction

Restriction removes oracle constraints. One must account for all additional
oracle interpretations it admits.

Given any allowed monotone oracle on `U union V_on`, assign it zero on every
omitted negative. No retained hard point lies below an omitted negative: a
positive has clique number `k`, and a retained negative has clique number `q`,
whereas an omitted negative has fewer than `q` nonempty parts. The extended
partial function is therefore monotone and satisfies the original promises.
Upward closure extends it to a total monotone function if required.

Apply this independently to every oracle. Original robust correctness implies
robustness for every interpretation allowed by the restricted promises. This
is the extension lemma already established in the distribution-transfer note.
It does not require efficiently computing the extension functions.

### Keep the retained negative weights unnormalized

Give positives their original probability weights, of total mass one. Give
each retained negative its **original nonconstant-distribution weight**, of
total mass `r`; do not renormalize these weights to sum to one.

The product mass of the restricted rectangle union is `mu_retained`. The
unnormalized weighted-cover theorem in
[RECTANGLE_VERTEX_COVER.md](RECTANGLE_VERTEX_COVER.md) gives a cover of cost

```text
tau <= min(r, sqrt(R * mu_retained)).
```

For its constant-fixed circuit `C`, let `alpha` be its positive error
probability, `beta` its error under the normalized onto distribution, and
`gamma` its error under the omitted distribution when `delta>0`. The fixing
certificate controls

```text
alpha + r*beta <= tau.
```

Its error on the original domain is consequently

```text
error_nc = alpha + r*beta + delta*gamma
         <= tau + delta
         <= delta + min(r, sqrt(R * mu_retained))
         <= min(1, delta + sqrt(R * mu_nc)).
```

The cap at one follows from `r+delta=1`. If `delta=0`, the omitted contribution
is simply zero and no omitted conditional distribution needs to be defined.

Renormalizing retained negatives would instead introduce `mu_on=mu_retained/r`
and lead to the weaker expression `sqrt(R*mu_nc/r)+delta`. The subprobability
construction avoids that loss by directly controlling the weighted error that
appears in the original distribution.

### Choosing between the constructions

The closure-mode and retained-domain constructions may choose different oracle
constants. Compute their exact cover costs, and choose the construction with
the smaller certified original-domain error. This proves the existence of one
ordinary monotone circuit, of no greater size than the supplied CLO, with

```text
error_nc <= min(1,
                sqrt(R*muhat_nc),
                delta + min(r, sqrt(R*mu_retained))).
```

A consequence using only original locality and the positive-union mass is

```text
error_nc <= min(1,
                sqrt(R*(mu_nc+kappa*delta)),
                delta + sqrt(R*mu_nc)).
```

This selection argument does not assert that a single assignment independently
minimizes both covers, or that a minimum cover minimizes the circuit's actual
error. A cover certifies an upper bound on error; the circuit may behave
correctly on some covered points as well.

In the published parameter range `5<=k<=n^(1/4)`, the omitted-color estimate
already proved in the distribution-transfer note gives

```text
delta <= q(1-1/q)^n <= q exp(-n/q) < 1/2.
```

Thus the additive correction is quantitatively controlled. The resulting
statement is still an approximation theorem for an already supplied robust
CLO, not a polynomial-time procedure for constructing a hard representation.

## 6. Executable verification

Run `python tools/verify_oracle_closure.py`. The standard-library verifier uses
exact rational weights and performs:

- Seven cube-gap examples, with 254 pointwise extremal identities. It checks
  the exponentially small designated locality, unit closure locality, robust
  correctness, and unit error of both constant assignments. The default
  antichain-only API rejects all six non-antichain cases.
- 20,576 single-rectangle closure checks on `n=4,k=3`, `n=5,k=4`, and
  `n=6,k=5`. The first domain includes every rectangle. The larger domains use
  every positive side and specified negative sides: singletons, downward
  closures of singleton onto negatives, full, onto, omitted, and empty sets.
  There are 10,634 strict
  locality increases among these cases.
- 153 overlapping-union family checks, including empty and repeated rectangle
  families. They verify the union-level bound and equality on retained inputs.
- Six integrations with actual robust guard DAGs. For each, it runs the closure
  construction and the retained-subprobability construction, evaluates both
  resulting ordinary circuits on the original hard domain, verifies the exact
  retained/omitted error decomposition, and checks the choice by cover cost.
  One case has zero locality; another retains just one nontrivial oracle after
  ordinary full-clique terms handle the other positives.

These finite domains are explicitly listed. Their enumeration and the
underlying hard-set representations can be exponentially large in succinct
graph parameters. The general statements follow from the proofs above, not
from the count of successful finite tests.
