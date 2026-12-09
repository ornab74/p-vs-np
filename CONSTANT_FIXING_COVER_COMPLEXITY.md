# Locality-Preserving Constant Covers Can Encode Set Cover

## Result and scope

A robust monotone circuit with local oracles can be rewritten using ordinary
constant-fixed copies of its outer circuit as guards. Choosing a smallest
family of guards whose eligible positive sets cover the hard positive domain
is NP-complete on explicitly listed finite domains. The theorem holds even
when every hard input is a distinct one-hot vector and the distributions are
uniform. It also holds at any prescribed fixed positive rational upper bound on
locality, using explicit dummy negatives.

The proof below gives a polynomial reduction from Set Cover, called Set
Covering in Richard M. Karp's
[*Reducibility among Combinatorial Problems* (1972), pp. 85–103](https://doi.org/10.1007/978-1-4684-2001-2_9).
No novelty claim is made. The reduction has an exact optimum identity and an
independently checked ordinary separator of size `2m-1`.

The optimization concerns constant substitutions in a **supplied** outer
DAG and containment in its given rectangle union. The constructed domains
are one-hot domains, not the source CLIQUE graph domains. The result does not
give an unrestricted monotone-circuit lower bound or resolve `P` versus `NP`.
The original reduction instance may have overlapping positive promises; the
compiled guard circuit satisfies `A_1`.

## 1. Eligible guards and the decision problem

Let `U,V subseteq {0,1}^N` be two nonempty, explicitly listed finite hard sets.
Assume that each side is an antichain and that no `u in U` satisfies `u<=v`
for any `v in V`, where the order is coordinatewise. The union of the two
sides need not be an antichain.

Let `D(x,y_1,...,y_R)` be a supplied monotone AND/OR DAG, with constants
allowed, robustly separating `U,V` for oracle promise rectangles
`U_j x V_j`. Write

```text
E = union_{j=1}^R (U_j x V_j).
```

For a Boolean vector `c in {0,1}^R`, define the ordinary guard, its accepted
negative inputs, and its eligible positive inputs by

```text
D_c(x) = D(x,c),
B_c    = {v in V : D_c(v)=1},
S_c    = {u in U : D_c(u)=1 and {u} x B_c subseteq E}.
```

Eligibility therefore requires both positive acceptance and containment of
the entire accepted-negative row in `E`. This is a structural containment
condition; no probability distribution is needed to check it.

The **constant-cover decision problem** asks, for an integer `h>=0`, whether
there are `t<=h` Boolean vectors `c_1,...,c_t` such that

```text
U = union_{i=1}^t S_{c_i}.
```

The domains, promises, and circuit are given explicitly. The threshold may
be binary encoded. Invalid or nonrobust specifications are rejected.

Here preservation of the old rectangle union means that the transformed
union is a subset of `E`. Equality is not required. This condition ensures
that locality does not increase for any product distribution on `U x V`.
It can be stronger than requiring only a particular numerical locality
bound; the NP-completeness claim is for the containment-based definition
above.

Constants need not obey the original oracle promises. They define ordinary
guards, which receive new oracle promises in the construction below.

## 2. Every eligible cover gives a robust `A_1` circuit

Suppose `c_1,...,c_t` form an eligible cover. Assign each `u in U` to its
first eligible vector, obtaining disjoint cells

```text
P_i = S_{c_i} minus union_{a<i} S_{c_a}.
```

Discard empty cells and their guards. Give a new oracle `z_i` the promises
`P_i x B_{c_i}`, and form

```text
F(x,z) = OR_i [D_{c_i}(x) AND z_i].
```

At a positive input assigned to `P_i`, both the guard and its new oracle
are one. At a negative input `v`, every accepting guard has
`v in B_{c_i}`, so its oracle is forced to zero. Every other guard already
rejects `v`. Thus `F` is correct for **every** admissible choice of total
monotone new oracles.

The new promises are feasible because they are subsets of the same
monotonically separable hard sides. The positive cells form a partition,
so every positive belongs to exactly one positive promise: the new CLO
satisfies `A_1`. Eligibility also gives

```text
E' = union_i (P_i x B_{c_i}) subseteq E.
```

Consequently `(p x q)(E') <= (p x q)(E)` for any separately normalized
nonnegative distributions `p,q`, including uniform distributions and
distributions having zero weights.

### Source-inclusive node accounting

Let `s` be the number of nodes in the supplied binary DAG, including input,
oracle, and constant sources. Substituting an oracle source by a constant
source preserves its node count. If `t` cells remain, copy the entire fixed
DAG once per cell, preserving sharing inside each copy. Add one new oracle
source and one AND gate per cell and `t-1` joining OR gates. This uses

```text
t*s + 2*t + (t-1) = t*(s+3)-1
```

nodes before merging. Merging equal ordinary and constant sources preserves
the circuit's function and ensures at most one source per label, as in the
source paper's convention. The reference compiler performs this merging and
removes nodes outside the output's ancestry, leaving a single output sink.
Both operations can only improve the bound; no sharing of internal gates
across different guard copies is needed.

## 3. Exact positive profiles always give a feasible cover

For `u in U`, put

```text
J(u) = {j : u in U_j},
c(u)_j = 1 if j in J(u), and 0 otherwise.
```

On a positive antichain, the least admissible monotone oracle family has
exactly the vector `c(u)` at `u`. Robustness therefore gives
`D_{c(u)}(u)=1`.

On a negative antichain, the greatest admissible family at `v` has vector
`a(v)_j=1` precisely when `v notin V_j`. If
`v notin union_{j in J(u)} V_j`, then `c(u)<=a(v)`. Monotonicity and robust
negative rejection imply

```text
D(v,c(u)) <= D(v,a(v)) = 0.
```

It follows that

```text
B_{c(u)} subseteq union_{j in J(u)} V_j.
```

For every index in that union, `u in U_j`, so
`{u} x B_{c(u)} subseteq E`. Hence `u in S_{c(u)}`. In particular, the
distinct exact positive profiles always supply a feasible cover with at
most `|U|` vectors. This includes the empty profile: in a general circuit
the all-zero constant vector can accept positives and be an eligible guard.

The profile normal form is developed further in
[POSITIVE_PROFILE_NORMAL_FORM.md](POSITIVE_PROFILE_NORMAL_FORM.md). Its
canonical partition can have more cells than an optimal eligible cover,
because eligibility does not require `c` to equal the original profile
of each assigned positive.

### Membership in NP

If a finite family covers `U`, keep one member covering each positive and
discard duplicates. Thus every YES instance has a witness containing at
most `min(h,|U|)` vectors, each of length `R`. No exponentially long
certificate is required when `h` is binary encoded.

Check the hard-side antichains, monotone separability, DAG, promises, and
robustness in polynomial time using the finite extremal criterion in
[ROBUST_CLO_CHARACTERIZATION.md](ROBUST_CLO_CHARACTERIZATION.md).
For each proposed vector, evaluate the supplied DAG on all hard points,
compute `B_c`, and test the defining row containment for each accepted
positive. The union coverage check is then polynomial in the explicitly
listed domain, DAG, promise, and witness encodings. This proves membership
in NP.

Enumerating all `2^R` candidates to optimize their cover is an exponential
reference algorithm. The verifier uses that algorithm only on small
instances; explicit hard domains do not make the candidate family small.

## 4. Polynomial reduction from Set Cover

Take a Set Cover instance with universe `[m]`, `m>=1`, and sets
`T_1,...,T_n`, `n>=1`, whose union is `[m]`. Let

```text
I = sum_{j=1}^n |T_j|
```

be its incidence count. Empty sets and duplicate sets are allowed. Every
universe element occurs in at least one set. This covered-universe version
is the usual Set Covering formulation in Karp's paper. Trivial empty
universes and uncovered-element inputs in other formulations can be
handled separately by a polynomial reduction.

### Hard inputs and oracle promises

Use `m+n` ordinary coordinates: `x_e` for every universe element and `z_j`
for every set. Let `u_e` be the one-hot vector at coordinate `x_e` and
`v_j` the one-hot vector at coordinate `z_j`. Put

```text
U = {u_e : e in [m]},
V = {v_j : j in [n]}.
```

All `m+n` hard inputs are distinct one-hot vectors, so their union is an
antichain. Give oracle `y_j` the promises

```text
U_j = {u_e : e in T_j},
V_j = {v_j}.
```

For example, the total monotone function `OR_{e in T_j} x_e`, with the
empty OR interpreted as zero, realizes these promises.

### Outer circuit and exact size

Define

```text
D(x,y) = OR_{e=1}^m [x_e AND (OR_{j:e in T_j} y_j)]
         OR OR_{j=1}^n [z_j AND y_j].
```

Every inner positive OR is nonempty. Writing all gates as binary gates,
the source-inclusive node count is exactly

```text
ordinary input sources                    m+n
oracle sources                              n
positive-branch gates                       I
negative-branch AND gates                   n
joining OR gates                        m+n-1
total                              I+2m+4n-1.
```

Indeed, an element of incidence degree `d_e>=1` requires `d_e-1` inner
OR gates and one AND gate. Thus all positive branches use
`sum_e d_e=I` gates. The size and explicit domain encoding are polynomial
in the Set Cover input.

### Robustness and locality

At `u_e`, only its positive selector is active. Every oracle whose set
contains `e` is forced to one, and at least one such oracle exists. Thus
the positive branch accepts under every admissible oracle interpretation.

At `v_j`, only the branch `z_j AND y_j` can be active. Oracle `y_j` is
forced to zero there. Thus the circuit robustly rejects every negative.

A pair `(u_e,v_j)` lies in `E` exactly when `e in T_j`. There are `I`
distinct such pairs, giving uniform locality

```text
mu = I/(m*n).
```

Positive promise overlap at `u_e` equals its incidence degree `d_e`.
The reduction does not impose `A_1` on the original promises.

## 5. Exact equality of the cover optima

For a constant vector `c`, let `K={j:c_j=1}`. Direct evaluation gives

```text
D_c(u_e)=1  iff  e in union_{j in K} T_j,
B_c = {v_j : j in K}.
```

The row-containment condition holds at `u_e` precisely when
`e in T_j` for **every** `j in K`. If `K` is nonempty, this condition also
implies positive acceptance. Consequently

```text
S_c = {u_e : e in intersection_{j in K} T_j},  if K is nonempty;
S_c = empty,                                if K is empty.
```

The second line uses the actual guard, which accepts no positives at the
all-zero substitution in this gadget. Interpreting an empty intersection
as the universe without checking acceptance would give the wrong answer.

Singleton vectors realize the original sets: for `K={j}`, the eligible
positive set is exactly `{u_e:e in T_j}`. Every nonempty multiple-index
candidate has eligible set contained in each singleton candidate indexed
by `j in K`.

Let `tau` be the minimum number of original sets covering `[m]`, and
`C_cov` the minimum number of eligible constant vectors covering `U`.

An original Set Cover of size `tau` gives `tau` singleton vectors, so
`C_cov<=tau`. Conversely, in any eligible cover discard empty candidates,
then replace each remaining vector by any singleton from its nonempty
support. Coverage cannot decrease and the number of chosen sets cannot
increase. Therefore `tau<=C_cov`, proving

```text
C_cov = tau.
```

The same threshold `h` is preserved by the reduction. Together with NP
membership, this proves that the constant-cover decision problem is
NP-complete.

### A different small ordinary circuit separates the same domains

The ordinary monotone separator

```text
C(x) = OR_{e=1}^m x_e
```

accepts every `u_e` and rejects every `v_j`. It has `m` sources and `m-1`
binary OR gates, for `2m-1` nodes. Thus the optimization hardness concerns
the chosen guard family derived from `D`; it does not imply that every
separator of these hard domains must be large.

## 6. Uniform dummy-negative padding

Add `d>=0` fresh ordinary coordinates and one one-hot negative point for
each, without adding any output branch or oracle negative promise.
The circuit rejects each dummy point for every substitution, so no `B_c`
contains one. Every eligible positive set and the optimum `C_cov` remain
unchanged.

With uniform measures on the expanded hard sides, locality becomes

```text
mu_d = I/[m*(n+d)].
```

The declared input width is `m+n+d`; the source-inclusive DAG still has
`I+2m+4n-1` nodes, since unused dummy coordinates require no source nodes.

For any fixed rational `0<epsilon<=1`, choose
`d=n*(ceil(1/epsilon)-1)`. Since `I<=m*n`, this ensures
`mu_d<=epsilon`. The expansion is polynomial for fixed `epsilon`, so
NP-completeness persists under any fixed positive rational locality cap. If
`epsilon` is supplied in binary and can be extremely small, this explicit
padding is not asserted to be polynomial in its bit length. It adds actual
hard points and coordinates, whose encoding cost must be counted.

## 7. Relationship to the repository's other optimization results

The minimum-cut theorem in
[ORACLE_FIXING_SIMULATION.md](ORACLE_FIXING_SIMULATION.md) minimizes a
rectangle-based error certificate for one constant substitution.
[ORACLE_FIXING_OPTIMIZATION_COMPLEXITY.md](ORACLE_FIXING_OPTIMIZATION_COMPLEXITY.md)
proves NP-completeness for minimizing the supplied circuit's actual fixing
error. The problem here minimizes the number of guards needed for a
pointwise locality-preserving cover. These are different objective
functions with different feasible constructions.

There is also a useful conditional consequence for lower-bound arguments.
Let `M` be the number of distinct exact positive profiles and `C_cov` the
minimum eligible cover count. The feasibility argument gives `C_cov<=M`.
If every robust `A_1` separator for the same hard pair and locality cap
has source-inclusive size at least `L`, the compiler gives

```text
C_cov*(s+3)-1 >= L,
C_cov >= ceil((L+1)/(s+3)).
```

This can force many guards as well as many profiles in a small original
circuit. It leaves a cover-count factor in the comparison; it does not by
itself give a lower bound on `s` independent of that factor. No assertion
that the explicit Set Cover reduction is the source CLIQUE hard domain
is needed or made.

## 8. Finite implementation checks

Run

```bash
python -E tools/verify_constant_fixing_cover.py
```

The standard-library reference verifier checks:

- all **441** covering incidence systems with `1<=m,n<=3`, allowing empty
  and repeated columns, and every one of their **3,354** constant vectors;
- the actual supplied DAG's positive and negative acceptance, the
  intersection formula for eligibility, and singleton domination;
- independently computed minimum original set covers and minimum eligible
  constant covers, with **1,719** threshold-certificate checks;
- compiled optimal-cover and exact-profile-cover DAGs, robust extremal
  certificates, positive overlap `A_1`, exact reduction node counts, compiled
  size bounds, merged source labels, rectangle-union containment, and exact
  nonuniform product masses;
- **12** uniform dummy-padding cases, **114** further constant vectors,
  and **45** further threshold checks;
- the separate-antichain assumption on a hard union that is not an
  antichain, a circuit with no oracles, an eligible all-zero substitution,
  an unused oracle source, and removal of redundant cover cells;
- the `2m-1` ordinary separator and **25** malformed or non-covering
  inputs that must be rejected.

The finite tests exercise the stated construction and edge cases. The
general NP-completeness statement follows from the reduction and witness
argument above, not from exhaustive experiments on bounded instances.
