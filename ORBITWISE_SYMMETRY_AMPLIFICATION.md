# An Orbitwise Acceptance Gap Gives Exact Monotone Amplification

## Scope

This note gives a sufficient condition for converting an already supplied
ordinary monotone approximation into an exact separator. Randomly relabel its
inputs, then take a monotone threshold of the relabeled outputs. The required
gap is between positive acceptance and acceptance on **every negative orbit**.
Global average error does not by itself provide that gap when the negative
domain has several orbits.

The argument is the elementary symmetry-and-amplification construction, with a
self-contained bounded-Bernoulli tail estimate and explicit binary-DAG size
accounting. No novelty or unrestricted lower-bound claim is made. In
particular, the theorem does not produce the missing unrestricted-to-monotone
representation.

## 1. Model and acceptance parameters

Let `U,V subseteq {0,1}^N` be finite nonempty disjoint hard sets. Let a finite
group `G` act by permuting the `N` input coordinates, preserve both hard sets,
and act transitively on `U`. Negatives may have several orbits. Write

```text
V = disjoint union of its G-orbits O.
```

Let `C` be an ordinary monotone binary AND/OR circuit of size `s`, counting
input and constant sources as nodes. There are no oracle inputs in this
theorem. Define uniform-within-orbit acceptance rates

```text
p = |{u in U : C(u)=1}| / |U|,
r_O = |{v in O : C(v)=1}| / |O|,
r = max_O r_O.
```

Assume a strict gap

```text
gamma = p-r > 0.
```

Thus `0<=r<p<=1`; in particular, neither a positive gap nor the amplification
conclusion is asserted for `p<=r`. The parameter `r` is not the overall false-
positive probability under a mixture of negative orbits.

For `g in G`, write `C_g(x)=C(g^(-1) x)`. A uniformly sampled `g` sends each
fixed positive uniformly over `U`, and each fixed negative uniformly over its
own orbit. This follows because all fibers of the orbit map have the same
size, equal to the corresponding stabilizer size.

## 2. Exact amplification theorem

Put

```text
M = |U|+|V|,
theta = (p+r)/2,
b = ceil(log_2(2M)),
T = ceil(2b/gamma^2),
K = ceil(T*theta).
```

All these quantities have unambiguous endpoint conventions. Because
`0<theta<1`, one has `1<=K<=T`. The integer bound avoids floating-point
evaluation of a logarithm in the reference implementation.

### Theorem

There exist `g_1,...,g_T in G`, with repetition allowed, such that

```text
F(x) = THR_{T,K}(C_{g_1}(x),...,C_{g_T}(x))
```

accepts every point of `U` and rejects every point of `V`. It has ordinary
monotone size at most

```text
T*s + 2 + 2*T*K <= T*s + 2 + 2*T^2.
```

Uniform independent sampling of the `g_i` succeeds simultaneously on all hard
points with probability at least `1/2`. Consequently

```text
T = O(log M / gamma^2),
size(F) = O(s*log M/gamma^2 + (log M)^2/gamma^4).
```

### A self-contained tail estimate

For a Bernoulli variable `Z` of mean `a`, put

```text
f(lambda) = log E[exp(lambda*(Z-a))].
```

One has `f(0)=f'(0)=0`, and `f''(lambda)` is the variance of a Bernoulli
variable under the exponential tilt. Hence `f''(lambda)<=1/4` and
`f(lambda)<=lambda^2/8` for all real `lambda`. For `T` independent copies,
Markov's inequality therefore gives

```text
Pr[sum Z_i - T*a >= T*d]
  <= exp(-lambda*T*d + T*lambda^2/8)
  <= exp(-2*T*d^2),
```

using `lambda=4d`. The lower-tail inequality follows with negative `lambda`.
The same derivation covers `a=0` and `a=1`.

### Proof of the theorem

Fix a positive `u`. The values `C_{g_i}(u)` are independent Bernoulli variables
of mean `p`. The threshold rejects only when their integer sum is below
`K=ceil(T*theta)`, which implies that it is strictly below `T*theta`. Thus
the failure probability is at most `exp(-T*gamma^2/2)`.

Fix a negative in orbit `O`. Its mean is `r_O<=r`. Threshold acceptance
requires a sum at least `K>=T*theta`, again giving failure probability at most
`exp(-T*gamma^2/2)`. These inequalities justify the rounding and cover both an
integral and a nonintegral value of `T*theta`.

By the chosen `T`, the per-point bound is at most `exp(-b)<=2^(-b)`. A union
bound over all `M` hard points makes total failure probability at most

```text
M*2^(-b) <= 1/2.
```

No independence between different hard points is assumed or needed. Fixing a
successful sample gives the exact separator.

Each relabeled copy preserves the original shared DAG and costs at most `s`
nodes; identical ordinary sources can be shared across copies. To implement
the final threshold, retain each state of the recurrence

```text
H(i,j) = H(i-1,j) OR (z_i AND H(i-1,j-1)),
H(i,0)=1, H(0,j)=0 for j>0,
```

where `z_i` is the already computed output of copy `i`. At most `2*T*K`
internal binary gates and two constant sources are added. The `z_i` are
existing nodes, so they are not charged as new input sources. Pruning nodes
outside the output's ancestry, if required by the one-sink circuit convention,
only decreases size. QED.

## 3. Existence, sampling and lower-bound consequences

The theorem first supplies a nonuniform existence statement. On graph inputs,
each vertex permutation takes `O(n log n)` bits to describe, so the sample
can be hardwired using `O(T*n log n)` bits. The construction has polynomial
size when `s`, `gamma^(-1)` and `log M` are polynomially bounded.

If the hard sets are explicitly listed and uniform group elements can be
sampled efficiently, a sampled circuit can be checked on every hard point.
Repeating until success has expected at most two trials. This is an algorithm
polynomial in the explicit listings and the displayed circuit-size bound; it
is not a polynomial-time verification or sampling certificate for exponentially
large succinct hard sets. Computing `p` and every `r_O` can also require those
large listings. Without such access, the existence argument still gives the
stated circuit-size implication.

If every exact ordinary monotone separator for the hard sets has size at
least `L`, then a supplied circuit with the stated orbitwise gap must satisfy

```text
T*s + 2 + 2*T^2 >= L.
```

There is also an explicit necessary gap bound. Put `B=2b+1` and suppose
`L>2`. Since `gamma<=1`, one has `T<=B/gamma^2`, and therefore

```text
(L-2)*gamma^4 <= B*s*gamma^2 + 2*B^2 <= B*s+2*B^2,
gamma <= ((B*s+2*B^2)/(L-2))^(1/4).
```

Equivalently, the positive part of `p-max_O r_O` obeys this bound. When the gap
is nonpositive that formulation is immediate. This bounds how far the
positive acceptance rate of a small circuit can exceed every negative-orbit
acceptance rate.

For the source CLIQUE hard sets, the ordinary monotone lower bound follows
from [Krajicek--Oliveira, Theorem 2](https://arxiv.org/html/1704.06241v3#S1.Thmtheorem2)
using no oracles, zero locality and vacuous `A_1`, in `5<=k<=n^(1/4)`.
Thus a polynomial-size ordinary circuit cannot have an inverse-polynomial
positive orbitwise gap in a regime where the inherited
`n^{Omega(sqrt(k))}` bound is superpolynomial. This conclusion uses both the
gap hypothesis and the exact lower bound. It is not a distributional lower
bound obtained merely by identifying global average error with an orbit rate.

The more economical one-sided construction, where every negative is already
correctly rejected, is treated in
[ONE_SIDED_SYMMETRY_CLEANUP.md](ONE_SIDED_SYMMETRY_CLEANUP.md).

## 4. Negative orbits in the source CLIQUE distribution

Take `3<=k<n` and `q=k-1`. The source positives are pure `k`-cliques; vertex
permutations act transitively on them. The source negatives are complete
exactly-`q`-partite graphs with nonempty parts. Their orbits are indexed by
unordered partition-size shapes

```text
lambda=(lambda_1,...,lambda_q),
lambda_i>=1, sum_i lambda_i=n.
```

Let `a_l` be the number of parts of size `l`. The orbit size is

```text
|O_lambda| = n! / [prod_i lambda_i! * prod_l a_l!].
```

Indeed, ordering all vertices gives the numerator; reordering within blocks
and permuting equal-size blocks gives the denominator. Distinct shapes cannot
be related by a vertex permutation, while any two partitions of the same shape
can be. Thus these are exactly the orbits.

Every such graph is induced by exactly `q!` labeled surjective colorings. The
source coloring distribution is therefore uniform over its `St(n,q)` negative
graphs, and the exact orbit mass is

```text
w_lambda = n! / [St(n,q) * prod_i lambda_i! * prod_l a_l!].
```

If `beta` denotes global false-positive probability, then

```text
beta = sum_lambda w_lambda*r_lambda.
```

This average can be small while one `r_lambda` equals one.

### Nonconstant coloring measure

Under uniform nonconstant colorings with `q` available colors, a shape with
`a` nonempty parts, `2<=a<=q`, has mass

```text
w_lambda^nc = |O_lambda| * (q)_a / (q^n-q),
```

where `(q)_a=q!/(q-a)!`. Each orbit is still uniform internally, so the
amplification theorem uses the same orbitwise condition for this larger domain.
Only the mixture weights and the list of allowed shapes change.

## 5. A tiny whole orbit can defeat the gap

Consider the unbalanced source shape

```text
lambda_*=(n-q+1,1,...,1).
```

Since `n>q`, its large part has size at least two, so

```text
|O_*| = binom(n,q-1),
w_* = binom(n,q-1)/St(n,q).
```

One also has `St(n,q)>=q^(n-q)`: put the first `q` vertices in distinct
blocks, then assign each remaining vertex to one of those blocks. These are
distinct unordered partitions because the first `q` vertices identify their
blocks. Consequently

```text
w_* <= n^(q-1)/q^(n-q).
```

This bound is smaller than every fixed inverse polynomial in `n` along, for
example, `n=(2r)^4`, `q=r-1`, `r>=5`. This is a statement about a distribution
weight, with no circuit-size inference yet.

To see why a global error bound cannot replace the gap condition, form the
ordinary monotone DNF

```text
C_*(x) = OR_{u in U} AND_{e in E(u)} x_e
         OR OR_{v in O_*} AND_{e in E(v)} x_e.
```

It accepts every positive. On source negatives, the first group of terms is
always zero, and the second group accepts exactly `O_*`, because the exactly-
`q`-partite negatives form an antichain. Hence

```text
p=1, beta=w_*, r_*=1, gamma=0.
```

The full orbit is invariant under every vertex permutation. Therefore every
relabeled copy of this particular circuit still accepts every point of `O_*`;
any nontrivial positive threshold of those copies does too. For the concrete
finite case `n=9,k=4`, its global false-positive probability is only
`36/3025<1/50`.

This displayed DNF can be large. The example proves failure of the implication
from small global error to an orbitwise gap; it does **not** supply a cheap base
circuit making precisely these errors, and it does not rule out a different
repair using additional computations.

### A sufficient condition using the smallest orbit mass

If an invariant negative distribution assigns positive mass `w_O` to every
orbit and `w_min=min_O w_O`, then `r<=beta/w_min`. Thus

```text
beta < p*w_min
```

does give a positive gap, at least `p-beta/w_min`. Very small orbit masses can
make this sufficient condition much stronger than a small constant error bound.
When the entire negative domain is one orbit, `w_min=1`, and the condition
reduces to `p>beta`, equivalently total conditional error less than one.

## 6. All-one fixing and negative promise coverage

Let `D(x,y_1,...,y_R)` be a robust monotone CLO of size `s`, with promise
rectangles `U_j x V_j`. Define the ordinary circuit

```text
C_1(x)=D(x,1,...,1).
```

It has size at most `s` and accepts every positive on any hard domain:
monotonicity in the oracle inputs and robustness give
`D(u,1,...,1)>=D(u,f_1(u),...,f_R(u))=1` for any admissible oracle family.
The constants do not need to satisfy the original promises.

If `V` is an antichain, put `B=union_j V_j`. At every negative outside `B`,
all greatest-admissible oracle values are one. The extremal characterization in
[ROBUST_CLO_CHARACTERIZATION.md](ROBUST_CLO_CHARACTERIZATION.md) therefore
gives `C_1(v)=0` there. For every negative orbit,

```text
r_O(C_1) <= |B intersect O|/|O|.
```

Thus a deficit of at least `eta>0` in every negative orbit's promise coverage
supplies the preceding threshold theorem with `p=1` and `r<=1-eta`.

### The one-sided AND construction is smaller

Because `C_1` already accepts every positive, an AND of relabeled copies is
enough. Each fixed negative is rejected by a random copy with probability at
least `eta`. With independent copies, the chance it survives all of them is
at most `(1-eta)^T`. Taking

```text
T = ceil((ln |V|+1)/eta)
```

makes the probability that any negative survives at most `exp(-1)<1`.
Every positive is still accepted by every copy. Hence some AND construction is
exact and has size at most

```text
T*s+(T-1) = T*(s+1)-1.
```

When `eta=1`, the fixed circuit is already exact and one copy suffices.
When `eta=0`, no amplification conclusion follows. This is an orbitwise
condition; negative transitivity is not required.

For an exact monotone lower bound `L`, write
`c=max_O |B intersect O|/|O|`. If `c<1`, apply the construction with
`eta=1-c`, and rearrange its size bound as in the positive one-sided theorem.
If `c=1`, the resulting necessary inequality is immediate. In both cases,

```text
max_O |B intersect O|/|O|
  >= max(0, 1-(s+1)*(ln |V|+2)/(L+1)).
```

For polynomial-size robust CLOs on the source family with growing `k`, this
forces coverage at least `1-n^(-Omega(sqrt(k)))` of **some** negative orbit.
Here `ln |V|=ln St(n,k-1)<=n ln(k-1)`, so the logarithmic factor is harmless
for the stated asymptotic consequence. The conclusion complements the
near-total positive coverage bound in
[ONE_SIDED_SYMMETRY_CLEANUP.md](ONE_SIDED_SYMMETRY_CLEANUP.md).

It does not force near-total negative probability mass: the heavily covered
orbit may have tiny mass. Moreover, coverage of the two separate promise
unions does not determine the measure of the union of their paired rectangles.
No new locality bound or unrestricted representation follows solely from this
coverage condition.

### Forced negative closure on a general domain

Without the negative antichain hypothesis, replace `B` by

```text
B_hat = union_j {v in V : some b in V_j satisfies v<=b}.
```

Only rejection outside this forced negative closure is automatic. For example,
take `U={11}`, `V={00,01}`, `D=y`, and promises `{11} x {01}`. Monotonicity
forces every admissible oracle to reject both negatives, so the CLO is robust.
All-one fixing accepts both negatives, although the designated negative union
contains only `01`. Its forced negative closure is all of `V`. The example
isolates the coverage qualification; the source exactly-partite negative
domain is an antichain and needs no such enlargement.

## 7. Finite verification

`tools/verify_orbitwise_symmetry.py` checks negative orbit sizes and masses by
independent coloring enumeration, including the multiplicities in the
nonconstant measure. It enumerates all vertex permutations in its selected
small source cases and checks uniform orbit images directly.

The verifier constructs actual relabeled DAGs followed by the shared binary
threshold recurrence, including examples with both false positives and false
negatives before amplification. It checks the result on the hard sets, checks
the full Boolean cube in the smallest graph domain, and compares the output
with direct threshold evaluation of the relabeled base circuit.

Separate exact rational binomial-tail calculations verify the rounding and
the per-point `2^(-b)` guarantee in selected cases, including endpoint means.
The suite also checks actual robust CLOs, all-one fixing, a greedy AND
amplification with the exact rational stopping bound, and the negative-closure
counterexample. The rare-orbit example and the displayed growing-family
arithmetic are checked separately. These finite checks validate the
constructions and formulas; the all-parameter statements follow from the
proofs above.
