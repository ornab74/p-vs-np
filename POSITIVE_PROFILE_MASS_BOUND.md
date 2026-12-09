# Positive Profile Mass and Entropy Bounds

## Status and scope

A small robust CLO on the source CLIQUE distributions must spread most
positive inputs among many different oracle supports. This note gives an
explicit mass bound, a Shannon entropy bound, and a bound on the number of
supports needed to cover almost all positives. No positive-overlap hypothesis
`A_d` is required.

The input is an **already supplied robust monotone CLO**. The quantitative
premise is the directional approximation theorem proved in
[SOURCE_DISTRIBUTIONAL_MONOTONE_BOUND.md](SOURCE_DISTRIBUTIONAL_MONOTONE_BOUND.md).
That theorem uses the classical sunflower approximation method; the
underlying directional estimates are in
[Krajicek--Oliveira, Section 4, Lemmas 5--6](https://arxiv.org/html/1704.06241v3#S4).
The deductions here do not construct a CLO from an unrestricted circuit and
do not settle P versus NP.

The result applies to every deterministic choice of an accepting subset of
the positive promise profile. Thus adding irrelevant positive promise bits
does not evade the lower bound. First remove oracle inputs that do not occur
in the circuit's reachable DAG, together with their promises. This preserves
robustness, decreases or preserves size and locality, and gives a well-defined
number `R_used` of retained oracle inputs. All profiles and selectors below
are formed after this removal.

The shared pruning and fixed-guard geometry are also developed in
[POSITIVE_PROFILE_NORMAL_FORM.md](POSITIVE_PROFILE_NORMAL_FORM.md), which
builds an actual `A_1` normal form from the full membership-profile cells.

## 1. Guards for profiles and accepting-support selectors

Let `3<=k<n`, let `q=k-1`, and use the hard sets and measures

```text
U = pure k-cliques on [n], uniformly distributed;
V = complete exactly-q-partite graphs, uniformly distributed.
```

The latter is equivalently the graph distribution of a uniform onto
`q`-coloring. Let `D(x,y_1,...,y_R)` be a robust monotone CLO with binary
AND/OR gates, constants allowed, size at most `s` counting all nodes, and
promises `U_j x V_j`. Write

```text
E_orig = union_j (U_j x V_j),
mu = Pr_{U x V}[E_orig],
J(u) = {j : u in U_j}.
```

Both hard sides are antichains. The least admissible oracle vector at a
positive `u` is therefore exactly `1_J(u)`. Robustness gives

```text
D(u,1_J(u)) = 1.
```

An **accepting-support selector** is any deterministic function `K` satisfying

```text
K(u) subseteq J(u),
D(u,1_K(u)) = 1             for every u in U.
```

There is always at least one selector, namely `K(u)=J(u)`. A selector may
instead choose an inclusion-minimal support, a minimum-cardinality support
with a fixed tie-breaking rule, or another accepting subset. No efficient
algorithm for finding that choice is assumed. Empty supports are permitted
when `D(u,0)=1`.

For each realized support `T`, define its cell and ordinary guard by

```text
P_T = {u in U : K(u)=T},
p_T = Pr_U[P_T],
C_T(x) = D(x,1_T),
E_T = {v in V : C_T(v)=1},
beta_T = Pr_V[E_T].
```

The cells partition `U`, each realized cell has positive mass, and
`sum_T p_T=1`. Substitution of oracle sources by constants gives an ordinary
monotone circuit of size at most `s`, without unfolding a shared DAG.
The selector condition ensures `C_T(u)=1` on its entire cell. A guard may
also accept other positive cells; no disjointness of guard acceptance sets
is claimed or needed.

### Guard-locality lemma

For every realized support,

```text
E_T subseteq union_{j in T} V_j.
```

To prove this, fix a negative `v` outside the union on the right. Since `V`
is an antichain, the greatest admissible oracle interpretation has value
one at `v` in every coordinate `j in T`. Its whole oracle vector dominates
`1_T`. If `D(v,1_T)=1`, monotonicity would force acceptance under that
admissible interpretation, contradicting robust rejection of `v`.

For any `u in P_T`, every index in `T` also lies in `J(u)`. Consequently,

```text
P_T x E_T subseteq E_orig,
E_ref = union_T (P_T x E_T) subseteq E_orig.
```

The positive cells are disjoint, so the refined union has the exact mass

```text
nu = Pr_{U x V}[E_ref] = sum_T p_T beta_T <= mu.
```

There is no union-bound factor `R` or overlap factor in this inequality.
For `T` empty, the lemma says `E_T` is empty and `beta_T=0`.

## 2. The directional premise and the strict threshold

Choose integers `2<=ell<=k-1` and `p>=2`. To avoid confusion, the scalar
`p` here is the sunflower parameter, while `p_T` is a cell probability.
Use the finite quantities from the source distributional theorem:

```text
M_sf = (p-1)^ell ell!,
r = binom(ell,2)/(k-1),
rho = Pr[a uniform (k-1)-coloring is onto],
eta = Pr_onto[a fixed ell-vertex set is rainbow],
a = binom(n-ell-1,k-ell-1)/binom(n,k),
A = s M_sf^2 a,
B = s M_sf^2 r^p/rho,
c = eta-B.
```

The finite theorem says that any ordinary monotone circuit of size at most
`s` either accepts at most `A` of the positive measure or accepts at least
`c` of the negative measure. Applied to `C_T`, whose positive acceptance
is at least `p_T`, this gives

```text
p_T > A  ==>  beta_T >= c.
```

The inequality on the left is **strict**. A cell with `p_T=A` is a light
cell, and its negative acceptance can be less than `c`. The argument does
not require the guard's positive acceptance to equal the cell's mass.

Assume `c>0` for the conclusions below. If a finite parameter choice gives
`c<=0`, it supplies no positive negative-acceptance threshold and these
conclusions cannot be obtained by dividing by `c`. The entropy conclusion
also requires `0<A<1`; outside that range the universal lower bound zero
remains available. In the source setting `A>0` automatically.

## 3. Mass, concentration, support count, and entropy

Let

```text
Hvy = {T : p_T>A},
Lgt = {T : 0<p_T<=A},
h = sum_{T in Hvy} p_T,
lambda_nu = min(1,nu/c),
delta_nu = max(0,1-nu/c).
```

The heavy-cell implication and exact refined-locality identity give

```text
nu >= c sum_{T in Hvy} p_T = c h,
h <= lambda_nu <= min(1,mu/c),
Pr_U[K(u) in Lgt] >= delta_nu >= max(0,1-mu/c).
```

These are mass statements. A few heavy labels may exist, but they cannot
carry more than the displayed fraction of positives.

### Any chosen collection of labels

For any collection `F` of at most `m` distinct supports,

```text
Pr_U[K(u) in F] <= min(1,m A+lambda_nu)
                <= min(1,m A+min(1,mu/c)).
```

Indeed, its heavy cells contribute at most `h`, and each of its light cells
contributes at most `A`. The bound applies to the most probable labels as
well as to an arbitrarily selected collection.

Let `N_delta` be the minimum number of labels whose cells have total mass
at least `1-delta`, where `0<=delta<=1`. For `A>0`,

```text
N_delta >= ceil(max(0,1-delta-lambda_nu)/A)
        >= ceil(max(0,1-delta-mu/c)/A).
```

In particular, the number `N` of realized supports satisfies

```text
N >= ceil(delta_nu/A) >= ceil(max(0,1-mu/c)/A).
```

These bounds remain valid when the right-hand side is zero. The exact
minimum needed to cover a positive target mass is of course at least one.

### Shannon entropy

For `0<A<1`, let `H(K)` be the entropy in bits of the selected support of a
uniform positive input. Then

```text
H(K) = sum_T p_T log_2(1/p_T)
     >= sum_{T in Lgt} p_T log_2(1/A)
     >= delta_nu log_2(1/A)
     >= max(0,1-mu/c) log_2(1/A).
```

The first inequality uses `p_T<=A` on the light cells and nonnegativity of
every heavy-cell entropy contribution. Equality at the light threshold
causes no loss.

Every selected support is a subset of the `R_used` retained oracle indices.
There are at most `2^R_used` such subsets. Therefore

```text
R_used >= H(K) >= max(0,1-mu/c) log_2(1/A).
```

This is true for **every** deterministic accepting-support selector of the
pruned circuit. Choosing smaller supports does not invalidate the bound.
No claim that every accepted input needs a nonempty support is used.

The elementary counting inequality `N<=2^R_used` also gives, when
`delta_nu>0`, the separate bound

```text
R_used >= log_2 N >= log_2(delta_nu/A).
```

This counting bound can be stronger than the entropy bound on the number
of oracle bits. The entropy conclusion additionally constrains how mass
is distributed across their support labels.

## 4. An explicit source-regime corollary

Assume

```text
n >= 2^256,
5 <= k <= n^(1/4),
ell = floor(sqrt(k)),
s <= n^(ell/16),
mu <= 1/16.
```

The explicit estimates in the source distributional note, with
`p=ceil(10 sqrt(k) log_2(n))`, give

```text
A <= a_0 = n^(-ell/16-3/4),
c >= 1/4.
```

One may replace the finite threshold `A` by the larger `a_0`: any cell with
`p_T>a_0` also has `p_T>A`. Its total mass is at most `4mu<=1/4`.
Thus **at least three quarters of the positive mass lies in cells of mass
at most `a_0`**, for every deterministic accepting-support selector.

It follows that

```text
N >= ceil((3/4) n^(ell/16+3/4)),
H(K) >= (3ell/64+9/16) log_2(n),
R_used >= H(K),
R_used >= (ell/16+3/4) log_2(n) + log_2(3/4).
```

The last line is the independent count-based bound just noted. Integer
oracle counts may be rounded up. More generally, for `0<=delta<3/4`,

```text
N_delta >= ceil((3/4-delta) n^(ell/16+3/4)).
```

Hence a collection of `m` labels covers at most

```text
min(1,m n^(-ell/16-3/4)+1/4)
```

of the positives. These inequalities quantify the mass that a large family
of profiles must carry, rather than merely asserting that many profiles
exist. The parameter threshold and exponent are inherited conservative
bounds, not optimized constants.

There is still no contradiction with a polynomial number of oracle inputs:
polynomially many bits can represent exponentially many support labels.
These are necessary conditions on a small robust monotone representation,
not a construction of one or an unrestricted lower bound.

## 5. Transfer from the nonconstant-coloring domain

Suppose the original robust CLO uses the repository's nonconstant-coloring
negative distribution. Let

```text
r_ret = Pr[onto | nonconstant]
      = Onto(n,k-1)/((k-1)^n-(k-1)),
mu_nc = its union locality before restriction.
```

The extension lemma in
[SOURCE_DISTRIBUTION_TRANSFER.md](SOURCE_DISTRIBUTION_TRANSFER.md)
preserves robustness when every negative promise is intersected with the
onto domain. The circuit, positive sides, support selectors, positive cell
masses, and their entropy are unchanged. The source locality obeys

```text
mu_on <= mu_nc/r_ret.
```

Consequently all the preceding bounds apply with this upper bound on the
source locality. For example,

```text
Pr_U[p_{K(u)}>A] <= min(1,mu_nc/(r_ret c)),
H(K) >= max(0,1-mu_nc/(r_ret c)) log_2(1/A),
N_delta >= ceil(max(0,1-delta-mu_nc/(r_ret c))/A).
```

In the explicit source size regime,

```text
H(K) >= max(0,1-4mu_nc/r_ret)
        * (ell/16+3/4) log_2(n).
```

The clean three-quarter-mass conclusions therefore follow from
`mu_nc<=r_ret/16`. A bound `mu_nc<=1/16` alone does not give that exact
three-quarter constant; its valid coefficient is instead
`max(0,1-1/(4r_ret))`. The conditioning factor must be retained.

## 6. Finite verification and limits

Run

```bash
python3 tools/verify_positive_profile_mass.py
```

The verifier constructs actual finite source guard CLOs, checks robustness,
forms their ordinary fixed guards, and checks the rectangle containment and
the exact identity `nu=sum_T p_T beta_T`. It enumerates every accepting-support
selector of an overlapping four-vertex edge-guard instance, includes an
empty-support fixture, checks removal of unreachable oracle inputs, and
checks nonconstant-to-onto conditioning with graph multiplicities.

Separate exact finite mass-lemma checks exercise strict threshold equality,
heavy-mass sharpness, concentration for every subset of labels, and exact
dyadic entropy certificates. The numerical entropy checks on non-dyadic
fixtures are sanity checks only. The source directional parameters are also
evaluated on the actual finite guard instances; their small-domain bounds
are often vacuous, as the theorem permits.

The proofs above, together with the explicitly cited directional theorem,
establish the general and asymptotic statements. Finite tests do not prove
those statements, do not test inputs of size `2^256`, and do not certify an
unrestricted representation theorem.
