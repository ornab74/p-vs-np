# One-Sided Error Can Be Removed by Positive Symmetry

## Scope and purpose

A supplied small base circuit is an additional hypothesis beyond a rare
exception family. This note gives a setting where that hypothesis does yield
an exact small separator: the base has **no false positives**, and input
coordinate permutations preserve the hard sets and act transitively on the
positive side.

The construction ORs suitably permuted copies of the base. It gives a
quantitative acceptance bound for sound monotone CLIQUE circuits and a
necessary positive-promise coverage bound for a small robust CLO. It does not
convert a general two-sided error bound into exact separation, and it does not
construct a robust representation from unrestricted circuits.

The argument is elementary finite-group averaging and a union bound. No
novelty claim is made. The inherited CLIQUE lower bound is explicitly credited
below.

## 1. Model and the symmetry hypothesis

Let `U,V subseteq {0,1}^N` be finite monotonically separable hard sets with
`M=|U|>=1`. Let `G` be a finite group of permutations of the `N` input
coordinates. Require

```text
g(U)=U and g(V)=V for every g in G,
G acts transitively on U.
```

For a permutation `g`, the point `g(x)` has the bit formerly at coordinate `i`
at coordinate `g(i)`. Thus `C(g^(-1)(x))` is implemented by replacing every
input label `x_i` of `C` with `x_{g(i)}`. This changes neither its monotonicity
nor its number of nodes.

Let `C` be an ordinary monotone binary AND/OR DAG, with constants permitted and
size `s` counting all source and internal nodes. Suppose

```text
C(v)=0 for every v in V,
p = Pr_{u uniform in U}[C(u)=1] > 0.
```

The error is one-sided: the positive false-negative probability is `1-p`, and
the negative false-positive probability is zero. The negative measure does
not matter for this pointwise soundness condition. All positive probabilities
in this note use the uniform measure, not an arbitrary noninvariant measure.

## 2. Exact amplification theorem

There are permutations `g_1,...,g_T in G` such that

```text
C_exact(x) = OR_{j=1}^T C(g_j^(-1)(x))
```

accepts every `U` and rejects every `V`, where

```text
T <= ceil((ln M + 1)/p),
size(C_exact) <= T*s + (T-1) = T*(s+1)-1.
```

Here `ln` is the natural logarithm. If `p=1`, use the identity permutation and
`T=1`; the original circuit is already exact. If `p=0`, every permuted copy
rejects every positive and this OR construction cannot amplify it.

### Proof

Write `A={u in U:C(u)=1}`, so `|A|=pM`. For any fixed positive `u`, a uniformly
random `g in G` has `g^(-1)(u)` uniformly distributed on `U`. Transitivity and
the equal sizes of point stabilizers give this exact uniformity. Hence

```text
Pr_g[C(g^(-1)(u))=0] = 1-p.
```

Choose `T` permutations independently and uniformly. The probability that a
fixed positive is missed by every copy is `(1-p)^T`. A union bound over the
`M` positives gives failure probability at most

```text
M*(1-p)^T <= M*exp(-p*T).
```

For `T=ceil((ln M+1)/p)`, this is at most `exp(-1)<1`. Some tuple of
permutations therefore accepts every positive. For every negative `v`, each
`g_j^(-1)(v)` belongs to `V`, so every copy rejects it. The OR remains sound
on all negatives, without any negative probability estimate.

Take `T` copies of the original DAG, preserving its internal sharing within
each copy, and add `T-1` binary OR gates. Merge source nodes carrying the same
input or constant label across copies. This preserves the usual source-count
convention and gives at most `T*s+T-1` nodes. QED.

### Exact rational stopping criterion

For finite verification one can avoid floating-point logarithms. When `0<p<1`,
let `B` be the least positive integer such that

```text
M*(1-p)^B < 1.
```

The same proof gives `T<=B`, and `B<=ceil((ln M+1)/p)`. The reference
implementation computes this criterion with exact rational arithmetic.

It then uses greedy covering of the explicit positive set by the sets `g(A)`.
For any uncovered set `W subseteq U`, the average of `|W intersect g(A)|`
over the action family is exactly `p*|W|`. Selecting a permutation of maximum
gain removes at least that fraction. After `B` steps fewer than one point can
remain, so the greedy construction meets the same bound.

## 3. What is and is not efficient

This is first a **nonuniform circuit existence theorem**. A successful list of
permutations can be wired into the circuit. Each coordinate permutation needs
`O(N log N)` bits of description. Since `ln M<=N ln 2`, an inverse-polynomial
acceptance fraction `p` and a polynomial-size base give polynomially many
copies and polynomial permutation advice.

The theorem does not assert a deterministic polynomial-time method for finding
that advice from a succinct description of exponentially large hard sets.
Enumerating all vertex permutations is factorial in the number of vertices.

When the hard sets and a balanced transitive action family are explicitly
listed, the greedy algorithm is polynomial in those lists and the supplied
DAG. For source CLIQUE, independent uniform vertex permutations can instead be
sampled efficiently. If all hard inputs are explicitly listed, one may test a
sampled tuple and repeat; the displayed probability gives a constant expected
number of trials. Testing all points can be exponential in succinct graph
parameters, so this is not an efficient unrestricted-circuit compiler.

The verifier checks exactly the properties the averaging proof uses: every
listed coordinate map is a bijection preserving `U,V`, and the images of each
positive are uniformly distributed on `U` over the listed actions. A finite
group acting transitively satisfies these checks. No claim that these checks
efficiently certify a succinctly supplied group is made.

## 4. Consequence of an exact lower bound

Suppose every ordinary monotone separator of `U,V` has size at least `L` in the
same source-inclusive node convention. The amplified separator gives

```text
L+1 <= T*(s+1)
     <= (s+1)*((ln M+1)/p+1)
     <= (s+1)*(ln M+2)/p.
```

Therefore every sound base satisfies

```text
p <= min(1, (s+1)*(ln M+2)/(L+1)).
```

The bound is also true when `p=0`. Equivalently, its positive false-negative
probability is at least

```text
max(0, 1-(s+1)*(ln M+2)/(L+1)).
```

This conclusion follows from the exact lower bound **because the one-sided
symmetry construction has been proved**. It is not an inference that exact
hardness automatically implies general two-sided distributional hardness.

### Source CLIQUE specialization

Take pure `k`-cliques on `[n]` as `U`, so `M=binom(n,k)`. Vertex permutations
act transitively on `U` and preserve either the exactly-`(k-1)`-partite negative
domain or the larger nonconstant-coloring negative domain. Hence the theorem
applies to a base rejecting every negative in either domain.

For `5<=k<=n^(1/4)`, Krajicek--Oliveira's
[Theorem 2](https://arxiv.org/html/1704.06241v3#S1.Thmtheorem2) gives an ordinary
monotone separator lower bound `L=n^{Omega(sqrt(k))}` by taking no oracles,
locality zero, and vacuous `A_1`. The theorem's size convention includes source
nodes. A circuit sound on the larger negative domain is sound on its source
subset, so the same lower bound applies to it.

Combining the results yields the displayed bound on `p`, with this value of
`L` and `ln M<=k*ln(e*n/k)`. If `k` grows without bound in the stated range,
a polynomial-size sound base can accept only an

```text
n^(-Omega(sqrt(k)))
```

fraction of the positive cliques, after absorbing polynomial factors. The
growing-`k` qualification matters: fixed `k` does not give that conclusion for
an arbitrary polynomial-size bound.

## 5. All-zero fixing forces nearly complete positive promise coverage

Let `D(x,y_1,...,y_R)` be a robust monotone CLO of size `s` on `U,V`, with
admissible oracle promises `U_j x V_j`. Define the ordinary circuit

```text
C_0(x)=D(x,0,...,0).
```

Replace the oracle sources in place by constant-zero sources. Its size is at
most `s`; merging equal sources or propagating constants can reduce it.

For every negative `v`, choose any admissible total monotone oracle family
`f`. Robustness and monotonicity in the oracle inputs imply

```text
D(v,0,...,0) <= D(v,f_1(v),...,f_R(v)) = 0.
```

Thus `C_0` has no false positives on **any** hard domain. The all-zero constants
need not themselves satisfy the oracle promises; the pointwise inequality is
the justification.

Suppose the positive side is an antichain, as on the source CLIQUE domain.
The least admissible oracle has value `1[u in U_j]` at `u in U`, by
[ROBUST_CLO_CHARACTERIZATION.md](ROBUST_CLO_CHARACTERIZATION.md). Put

```text
K = union_j U_j,
kappa = |K|/|U|,
p_0 = Pr_{u uniform in U}[C_0(u)=1].
```

For `u outside K`, every least-oracle value is zero, so robustness gives
`C_0(u)=1`. Consequently

```text
p_0 >= 1-kappa.
```

Under the symmetry hypothesis, if `kappa<1`, exact amplification can use

```text
T <= ceil((ln M+1)/(1-kappa))
```

copies. Combining with an exact lower bound gives the necessary
coverage inequality

```text
1-kappa <= min(1, (s+1)*(ln M+2)/(L+1)).
```

If `kappa=1`, it holds trivially; it does not claim `C_0` must reject all
positives in that case. An outer circuit may accept positives independently of
all its oracles.

For polynomial-size robust CLOs on the source family with growing `k`, this
forces

```text
kappa >= 1-n^(-Omega(sqrt(k))).
```

This is a necessary condition on **positive promise coverage**, without a
locality or overlap assumption. The published partition-and-guard construction
already covers all positives, so the conclusion is consistent with that
construction. Covering almost every positive does not establish small locality,
bounded overlap, or a polynomial-size robust compiler.

### Closure qualification outside positive antichains

On a general positive domain replace `K` by

```text
K_hat = union_j {u in U : some a in U_j satisfies a<=u}.
```

Only the guarantee `p_0>=1-Pr_U[K_hat]` is automatic. For example,
`U={01,11}`, `V={00}`, `D=y`, and promises `{01} x {00}` define a robust CLO.
Its designated positive coverage is one half, but zero fixing rejects both
positives. The forced positive coverage is one. This example does not satisfy
positive transitivity under coordinate permutations; it isolates why the
coverage lemma needs the stated antichain or closure qualification.

## 6. Verification and remaining scope

Run `python tools/verify_one_sided_symmetry.py`. The implementation constructs
actual permuted copies of a supplied DAG, shares equal ordinary sources, and
ORs the copies. The finite suite checks action balance, exact greedy coverage,
the rational stopping bound, source-inclusive size, and the circuit outputs.

It includes exhaustive small monotone truth tables, all nonempty accepted
positive families in a small CLIQUE domain, larger selected CLIQUE families,
robust all-zero-fixing examples, `p=0` and `p=1`, invalid actions, and the
non-antichain closure counterexample. Larger hard-domain checks are not
described as full-cube enumeration.

| Finite check | Count |
|---|---:|
| Small monotone or deliberately shared DAG bases | 18 |
| Full-cube evaluations for those bases | 152 |
| Additional zero-acceptance truth-table cases rejected | 11 |
| Exhaustively enumerated random-permutation tuples | 258 |
| Exact rational stopping-bound cases | 210 |
| Sound CLIQUE bases | 27 |
| Full-cube evaluations for CLIQUE cases with `n<=5` | 9,152 |
| Additional hard-input evaluations at `n=6,k=4` | 420 |
| Robust zero-fixing examples | 22 |
| Zero-fixed examples amplified to exact separation | 19 |
| Zero-acceptance robust boundary examples | 3 |
| Non-antichain positive-closure counterexample | 1 |
| Invalid cleanup requests rejected | 8 |

The one-sided source cleanup question therefore has a positive answer when
the sound base accepts an inverse-polynomial fraction of the symmetric
positives. A general two-sided approximate base requires an additional
argument. The missing unrestricted-to-robust-representation implication also
remains open.
