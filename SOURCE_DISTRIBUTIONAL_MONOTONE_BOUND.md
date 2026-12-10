# A Distributional Monotone Bound on the Source CLIQUE Measures

> **Subsequent guarded extension:** [UNIFORM_GUARDED_SUNFLOWER_APPROXIMATION.md](UNIFORM_GUARDED_SUNFLOWER_APPROXIMATION.md) obtains simultaneous directional exceptional sets for mixed graph/oracle circuits with an explicit guard-group width parameter W. The ordinary estimates remain unchanged; per-fixing errors cannot in general be substituted into a graph-dependent oracle fixing without accounting for the simultaneous quantifier.

## Status and attribution

The exact-separation lower bound alone does not imply a distributional one.
This note obtains the missing distributional statement from the **directional
approximation estimates used in its proof**. It then supplies the previously
conditional premise of
[ORACLE_FIXING_SIMULATION.md](ORACLE_FIXING_SIMULATION.md), in an explicit
source-domain size regime.

The underlying method is the classical sunflower approximation method for
monotone CLIQUE circuits. The directional estimates are stated as Lemmas 5--6
of [Krajicek--Oliveira, Section 4](https://arxiv.org/html/1704.06241v3#S4), which
credits [Boppana--Sipser, Section 4.2, Lemmas 4.3--4.4](https://www2.karlin.mff.cuni.cz/~krajicek/boppana_sipser.pdf)
and Alon--Boppana. The elementary construction and error accounting below
explain why these estimates apply to an arbitrary ordinary monotone circuit,
including one that already makes errors. No novelty claim is made.

The hard sets and distributions remain the published source ones. The result
does not apply automatically to tagged or otherwise diluted hard distributions,
or to unrestricted circuits containing negations.

## 1. Finite model and parameters

Let `3<=k<n`, `q=k-1`, and let the input coordinates be the `binom(n,2)`
undirected graph edges. Let

```text
U = {pure k-cliques on [n]},
V = {complete graphs with exactly q nonempty parts}.
```

Use the uniform measure on `U`. The negative measure is induced by a uniform
`q`-coloring conditioned on being onto. Each graph in `V` has exactly `q!`
onto colorings, so this is also uniform on `V`.

Let `C` be any ordinary monotone AND/OR circuit of size `s`, counting all
nodes, with binary internal gates and constants allowed. Define

```text
alpha = Pr_U[C(u)=0],
beta  = Pr_V[C(v)=1],
err(C) = alpha+beta.
```

The error is the sum of conditional errors. Equal-prior classification error
is `err(C)/2`.

For arbitrary integers

```text
2<=ell<=k-1,  p>=2,
M=(p-1)^ell * ell!,
r=binom(ell,2)/q,
rho=Pr[a uniform q-coloring of [n] is onto],
eta=Pr_onto[a fixed ell-vertex set is rainbow],
```

put

```text
a = binom(n-ell-1,k-ell-1)/binom(n,k),
A = s*M^2*a,
B = s*M^2*r^p/rho.
```

Here `ell+1<=k`, so both binomial coefficients use ordinary nonnegative
indices. The finite bounds may be vacuous for some parameter choices; that
does not affect their validity.

Both conditioning quantities have exact finite formulas. Write

```text
Onto(n,q) = sum_{i=0}^q (-1)^i binom(q,i)(q-i)^n.
```

Then

```text
rho = Onto(n,q)/q^n,

eta = (q)_ell *
      sum_{i=0}^{q-ell} (-1)^i binom(q-ell,i)(q-i)^(n-ell)
      / Onto(n,q).
```

The factor `(q)_ell` assigns distinct colors to the selected vertices;
inclusion-exclusion forces every color not used there to occur outside.
A simpler lower bound that will suffice later is

```text
eta >= 1-r/rho.
```

Indeed, before conditioning, a collision within the selected vertices has
probability at most `binom(ell,2)/q`. Conditioning on an event of probability
`rho` increases this upper bound by at most `1/rho`.

## 2. The finite directional approximation statement

There is a monotone DNF `C_tilde` consisting of at most `M` clique indicators,
each using at most `ell` vertices, such that

```text
Pr_U[C=1 and C_tilde=0] <= A,
Pr_V[C=0 and C_tilde=1] <= B.
```

The empty DNF is the constant zero. An empty or singleton indicator is the
constant one. The approximator need not agree with `C` everywhere, and the
two displayed bounds control different error directions.

### Construction and why the estimates hold

Represent a clique indicator by its vertex set. At every gate keep a family
of at most `M` such sets, each of size at most `ell`. Normalize singleton
indicators to the empty indicator, and remove duplicate or absorbed terms.

An edge source is its two-vertex indicator. A zero source has no terms; a
one source has the empty indicator. At OR gates take the union of the two
families. At AND gates form every union `X union Y` of two child sets,
complete it to a clique indicator, and discard unions larger than `ell`.

Completing an AND to a clique can only remove accepted graphs. On a pure
positive clique it changes nothing: each nonconstant accepted child indicator
has its vertex set inside that positive clique. Thus a newly lost positive at
this step must contain one of the discarded sets, of size at least `ell+1`.
There are at most `M^2` candidate unions at a gate. Every particular discarded
set occurs in at most `binom(n-ell-1,k-ell-1)` positive cliques.

To shorten a family larger than `M`, find `p` sets whose pairwise intersections
are the same core and replace them by that core. This is a sunflower
replacement. The usual sunflower bound guarantees such a family whenever
there are more than `(p-1)^ell ell!` distinct sets of size at most `ell`.
For completeness, pad shorter sets with private elements to make them
`ell`-uniform. A maximal disjoint subfamily has fewer than `p` members unless
it is already a sunflower. Its union has at most `ell(p-1)` elements and
meets every set. Pigeonholing one of these elements and inducting on `ell`
gives the displayed bound. Private padding elements cannot occur in the
core of a sunflower with at least two members, so its original sets also
form a sunflower.

A replacement enlarges the accepted set and therefore creates no new
positive loss. Under an unconditioned random coloring, fix a specific
injective assignment of colors to the core. The petals are disjoint, so
their failures to complete rainbow sets are independent under this stronger
conditioning. Each petal fails with probability at most `r` by the collision
union bound, uniformly over the chosen core assignment. Their joint failure
probability is therefore at most `r^p`. Average this bound over all injective
core assignments. If the core has a collision, its indicator rejects and no
new acceptance occurs. Thus the unconditional gain probability is at most
`r^p` as well.

An OR gate starts with at most `2M<=M^2` terms; an AND gate starts with at most
`M^2`. Every replacement strictly decreases the number of terms. There are
at most `M^2` replacements per internal gate.

Finally, trace the first gate where the original and approximate values
violate the relevant direction. Monotonicity ensures that it must be one of
the local losses or gains just described. A union bound over at most `s`
internal gates proves the positive estimate and an unconditional negative
estimate `s*M^2*r^p`. Restricting those negative error colorings to the onto
ones and dividing by `rho` gives `B`.

This is a proof for arbitrary ordinary monotone `C`. It never assumes that
`C` separates the hard sets exactly. It also preserves shared DAG nodes;
the union bound counts gates, not unfolded formula occurrences.

## 3. An explicit finite distributional lower bound

### Theorem

With the parameters above, every size-`s` ordinary monotone circuit satisfies
the following dichotomy:

```text
alpha >= 1-A
    or
beta >= eta-B.
```

In particular,

```text
err(C) >= max(0, min(1-A, eta-B)).
```

### Proof

If the approximator is identically zero, every positive accepted by `C`
belongs to the positive directional-error set. Hence `1-alpha<=A`.

Otherwise the approximator contains a clique indicator on at most `ell`
vertices. Its negative acceptance probability is at least `eta`: a larger
fixed `ell`-set being rainbow suffices for that smaller indicator to accept.
At most `B` of the negative measure can be accepted by the approximator
while being rejected by `C`. Thus `beta>=eta-B`. QED.

The finite formula makes every conditioning loss explicit. It is often
stronger than the coarse constant corollary below, and can also be evaluated
outside that corollary's asymptotic range.

## 4. A fully stated source-regime corollary

Suppose

```text
n >= 2^256,
5 <= k <= n^(1/4),
ell = floor(sqrt(k)),
p = ceil(10 sqrt(k) log_2(n)).
```

Then every ordinary monotone circuit satisfying

```text
s <= n^(ell/16)
```

has

```text
Pr_U[C=0] + Pr_V[C=1] >= 1/4.
```

Equivalently, its equal-prior error is at least `1/8`. The deliberately
conservative threshold `2^256` makes the elementary estimates explicit; no
claim of an optimized threshold or exponent is made.

### Parameter estimates

For `u=log_2(n)>=256`, the inequality `10u<=2^(u/16)` holds at the left
endpoint and the ratio of its right side to `u` is increasing thereafter.
Therefore

```text
M = (p-1)^ell ell!
  <= (10 k log_2(n))^ell
  <= n^(5ell/16).
```

The first estimate uses `ell!<=ell^ell`, `ell<=sqrt(k)`, and
`p-1<10 sqrt(k) log_2(n)`. Also,

```text
a = (k)_(ell+1)/(n)_(ell+1)
  <= (k/n)^(ell+1)
  <= n^(-3(ell+1)/4).
```

It follows that

```text
A <= n^(-ell/16-3/4) <= 1/2.
```

The onto-conditioning factor is bounded without asymptotic notation. A union
bound for missing colors and Bernoulli's inequality give

```text
1-rho <= q*(1-1/q)^n
       <= q*(q-1)/(n+q-1)
       <= k^2/n
       <= 1/k^2
       <= 1/25.
```

In particular `rho>=3/4`. Since `ell>=2` and `ell^2<=k`,

```text
r = ell(ell-1)/(2(k-1)) < 1/2,
eta >= 1-r/rho >= 1/3.
```

Using the chosen `p`,

```text
B <= (4/3) * n^(ell/16+5ell/8-10sqrt(k))
  <= (4/3) * n^(-149ell/16)
  <= 1/12.
```

Thus `1-A>=1/2` and `eta-B>=1/4`. The finite dichotomy proves the corollary.

Because `ell>=sqrt(k)/2`, this is a distributional
`n^{Omega(sqrt(k))}` monotone lower bound. For a growing family such as
`n=(2r)^4, k=r`, every polynomial-size ordinary monotone circuit eventually
lies below the displayed threshold and has total conditional error at least
`1/4`. This is stronger than merely saying that an exact separator is large.

## 5. Consequence for constant fixing, without an overlap assumption

Let a robust source-domain CLO have size

```text
s <= n^(floor(sqrt(k))/16),
```

in the parameter range of Section 4. Let `R` be its rectangle count and
`mu` its union locality. The hard sides are antichains, so
[ORACLE_FIXING_SIMULATION.md](ORACLE_FIXING_SIMULATION.md) produces a
same-size ordinary monotone circuit with total conditional error at most
its minimum rectangle-cover cost `tau`, where

```text
tau <= min(1,sqrt(R*mu)).
```

The new distributional premise is now available on these exact measures.
Consequently,

```text
tau >= 1/4,
R*mu >= 1/16.
```

No `A_d` positive-overlap condition is used in this consequence.

Unused oracle inputs can first be removed together with their promises.
Their removal preserves robustness and cannot increase locality. If
`R_used` and `mu_used` are the retained parameters, each used oracle has
a source node, so `R_used<=s`. Applying the same argument gives

```text
R_used*mu_used >= 1/16,
s*mu >= 1/16.
```

This is a necessary size-locality tradeoff, not the published stronger
constant-locality lower bound with bounded overlap. Polynomial `R` with
constant `mu` can readily satisfy the product inequality; it does not by
itself exclude a polynomial robust CLO in that regime.

### Transfer to the repository's nonconstant-coloring measure

Let `r_ret=Pr[onto | nonconstant]`. The positive measure is unchanged, while
the nonconstant negative measure is a mixture of the retained source measure
and the omitted negative measure. Write `beta_off` for the false-positive
probability on that omitted part, taking it to be zero when the part is empty.
For any ordinary monotone circuit of the stated small size,

```text
err_nc = alpha + r_ret*beta_on + (1-r_ret)*beta_off
       = r_ret*(alpha+beta_on) + (1-r_ret)*(alpha+beta_off)
       >= r_ret/4.
```

Now start instead with a robust CLO on the nonconstant-coloring hard domain.
Restrict each negative oracle promise to the onto subdomain. Robustness of
this operation is justified by the
[admissible-oracle extension lemma in Section 4 of the distribution-transfer note](SOURCE_DISTRIBUTION_TRANSFER.md#4-robustness-survives-the-restriction):
every interpretation admissible for the restricted promises extends to one
admissible for the original CLO, with the same values on retained hard inputs.
It would be invalid to assume this preservation for arbitrary promise
restrictions without that lemma.

The restricted circuit has the same size, and conditioning its rectangle union
gives `mu_on<=mu_nc/r_ret`. Apply the source product bound before undoing
conditioning:

```text
R*mu_on >= 1/16
    => R*mu_nc >= r_ret/16.
```

Removing unused oracles as above also gives `s*mu_nc>=r_ret/16`. These
original-domain consequences require no additional asymptotic assumption
beyond the stated `n,k,s` range. The retained factor appears only once because
the product bound is first applied on the source domain.


### An arbitrary-size reformulation

Keep the same `n,k` range and put
`L=n^(floor(sqrt(k))/16)`. For any robust source CLO, with no advance size
restriction, the two cases `s<=L` and `s>L` give

```text
s >= min(L, 1/(16*mu))       when mu>0,
s > L                       when mu=0.
```

On the nonconstant-coloring domain the corresponding statements are

```text
s >= min(L, r_ret/(16*mu_nc))  when mu_nc>0,
s > L                         when mu_nc=0.
```

These are merely the case-split reformulations of the proved small-size
product bounds. They give a useful lower bound when locality is sufficiently
small. At constant locality the second entry of either minimum is only a
constant, so this does not resolve the constant-locality, unrestricted-overlap
CLO question.


## 6. Consequences for the cleanup question

For these source measures and this size range, an ordinary monotone base
circuit with total conditional error below `1/4` does not exist. Thus a
generic argument beginning with such an already-small accurate monotone
source base has a false premise in the growing hard-parameter regime.

The conclusion depends on the exact source domain and measure. A tagged
construction can hide hard inputs in a very small portion of a larger
uniform domain, so its small average error does not contradict this theorem.
Nor does the theorem say that an unrestricted circuit with negations has
large error: the directional approximation construction uses monotonicity.

The main missing implication is unchanged. One still needs to derive a small
robust representation with useful parameters from unrestricted circuits, or
establish another unrestricted lower bound. This note supplies one concrete
distributional premise for the approximation route and records its precise
limits.

## 7. Verification scope

`tools/verify_distributional_monotone_bound.py` implements the finite
sunflower approximator, including clique completion, truncation, absorption,
and sunflower replacement. On explicitly enumerated small hard sets it checks:

- the two directional errors against exact rational bounds;
- containment of every positive directional error in a discarded-set event;
- containment of every negative directional error in a sunflower-gain event;
- exact onto and rainbow probabilities and the conditioning loss;
- the finite lower-bound dichotomy for the supplied ordinary DAGs.

Three small original-domain cases separately check the retained/omitted error
mixture on thirty actual ordinary DAGs and the rectangle-union conditioning
identity, with exact coloring multiplicities. The oracle-extension lemma itself
is covered by the existing distribution-transfer verifier.

It also enumerates individual sunflower replacements independently, including
sharp small examples, and verifies the sufficient arithmetic inequalities in
large parameter cases. Those arithmetic checks never construct `q^n` at the
enormous asymptotic threshold.

The small cases use arbitrary valid finite approximation parameters, including
values below the asymptotic lower-bound range, to exercise actual replacements.
They do not claim to enumerate all circuits or verify the asymptotic theorem
by experiment. The general conclusion follows from the construction and
estimates above.

