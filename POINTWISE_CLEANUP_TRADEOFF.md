# Distributional-to-Pointwise Cleanup Tradeoff

Any lower-bound endpoint must separate the named positive and negative hard sets pointwise. Average correctness under an audit distribution is not enough.

This note states sufficient amplification and locality bounds. The union bound gives an upper bound on the cost of combining oracles; it does not prove that the cost must be incurred.

## 1. Average error does not imply pointwise correctness

Let `Omega` be a finite hard set and let `D` be uniform on `Omega`.

A classifier of average error `epsilon` may be wrong on an arbitrary subset of size

```text
epsilon * |Omega|.
```

Thus a constant or inverse-polynomial average error can leave many hard-set errors. A cleanup theorem needs an additional hypothesis about the error or its structure.

## 2. Integrality threshold and nonuniform measures

### Uniform-measure lemma

If a deterministic classifier has uniform average error

```text
epsilon < 1/|Omega|,
```

then it is correct on every point of `Omega`: one error would contribute exactly `1/|Omega|`.

### General finite-measure version

If `D` has positive mass at every point, let

```text
p_min = min_{x in Omega} D(x).
```

Average error strictly below `p_min` implies pointwise correctness. For a nonuniform measure, the threshold `1/|Omega|` need not suffice.

This distinction matters for the repository's nonconstant-coloring measure. A complete multipartite graph with `j` nonempty parts has probability

```text
(q)_j / (q^n-q),  where q=k-1.
```

For `q>=2`, the least atom among nonconstant negative graphs has mass `q(q-1)/(q^n-q)`. Under the product with uniform positive clique graphs, the least hard-pair atom is therefore

```text
q(q-1) / [binom(n,k) * (q^n-q)].
```

The surjective-coloring measure used by the published lower bound is uniform on its negative graphs. See [SOURCE_DISTRIBUTION_TRANSFER.md](SOURCE_DISTRIBUTION_TRANSFER.md) for the exact domains and transfer.

## 3. Pointwise randomized error amplification

Suppose a distribution over Boolean classifiers has the stronger guarantee

```text
for every x in Omega,
Pr_r[C_r(x) != f(x)] <= rho,
```

where `rho<1/2`. Let `gamma=1/2-rho>0`.

Take an odd number `R` of independent samples and output their majority. For each fixed `x`, Hoeffding's inequality gives

```text
Pr[majority is wrong on x] <= exp(-2 gamma^2 R).
```

Consequently, for `0<delta<1`, any odd `R` satisfying

```text
R >= [ln |Omega| + ln(1/delta)] / (2 gamma^2)
```

suffices, by a union bound, for simultaneous correctness on every input with probability at least `1-delta`. In particular, a deterministic fixing of the samples exists. For constant `rho<1/2`, one may choose

```text
R = O(log |Omega| + log(1/delta)).
```

This is a sufficient number of repetitions, not a lower bound on the number needed by every construction.

### Robustness when the samples are CLOs

A CLO must work for every admissible oracle interpretation. A guarantee for each fixed interpretation separately does not automatically permit one random seed to be fixed for all interpretations at once.

A sufficient hypothesis is the stronger pointwise statement

```text
for every x in Omega,
Pr_r[every admissible interpretation F_r gives
     C_r(x,F_r)=f(x)] >= 1-rho.
```

Then the same majority argument counts samples that are correct uniformly over all their allowed oracles. A majority of these good samples forces the correct final output regardless of the other samples' oracle values.

This hypothesis also follows when each sampled CLO robustly computes a fixed Boolean classifier `g_r` on the domain and the distribution of those classifiers has the stated pointwise error bound. Neither robust hypothesis follows from an average audit failure bound.

## 4. Monotonicity and circuit size

Majority is monotone and has a fan-in-two monotone circuit with `O(R^2)` gates, for example by dynamic programming on threshold counts.

If every sampled classifier has size at most `s`, their majority can therefore have size

```text
O(R*s + R^2).
```

For CLO samples, this count retains all oracle inputs and the same oracle promises. Under the robust hypothesis above, the fixed amplified circuit is a robust separator.

## 5. Actual CLIQUE hard-set cardinalities

Use `n` for graph vertices, `k` for clique size, `q=k-1` for available colors, and `S(n,j)` for Stirling numbers of the second kind. The positive and negative hard sets have exact sizes

```text
|U|    = binom(n,k),
|V_on| = S(n,q),
|V_nc| = sum_{j=2}^q S(n,j).
```

The first negative set uses exactly `q` nonempty parts; the second uses between two and `q` parts. These count distinct graphs, not labeled colorings.

For the targeted regime

```text
5 <= k <= n^(1/4),
```

one has

```text
log |V_on| = Theta(n log(k-1)),
log |V_nc| = Theta(n log(k-1)).
```

### Proof of the scale

There are `q^n` labeled colorings. The omitted-color union bound is below `1/2` in this regime, as proved in [SOURCE_DISTRIBUTION_TRANSFER.md](SOURCE_DISTRIBUTION_TRANSFER.md). Hence

```text
q^n / (2 q!) <= S(n,q) <= q^n.
```

Taking logarithms and using `log(q!)<=q log q` gives a lower bound `(n-q)log q-1` and an upper bound `n log q`. Since `q<n^(1/4)`, these are of the same order. Also `|V_on|<=|V_nc|<=q^n`.

Finally, `|U|<=2^n`, so both the hard-input union `U union V` and the hard-pair set `U x V` have logarithmic cardinality `Theta(n log(k-1))` for either choice of `V`.

The graph edge encoding has `Theta(n^2)` bits, but that is not the logarithm of the number of these specially structured hard graphs. The previous `Theta(n^2)` hard-set estimate was incorrect.

Thus, for Boolean-classifier majority and constant error margin, the sufficient repetition count becomes

```text
R = O(n log(k-1) + log(1/delta)).
```

For a protocol whose outputs are edge indices rather than Boolean labels, a separate composition rule is needed; majority of indices is not supplied by this argument.

## 6. Locality and overlap accumulation

Suppose the `j`th sampled CLO has oracle-rectangle union `E_j` with locality at most `mu` under the same hard-pair measure. The combined circuit uses the union of these families, so

```text
mu_total = D(union_{j=1}^R E_j)
         <= min(1, sum_{j=1}^R D(E_j))
         <= min(1, R*mu).
```

No independence of rectangles is needed for this bound. Their overlap can make the actual union mass much smaller. In particular, identical rectangle unions can retain locality `mu` after arbitrarily many repetitions.

Therefore

```text
mu <= mu_star/R
```

is a **sufficient union-bound budget** for final locality at most `mu_star`. It is not a necessary starting locality.

For fixed target confidence, one sufficient budget to preserve the repository's `1/50` locality target is

```text
mu <= 1/(50R),
with R=O(n log(k-1)).
```

This does not rule out constant starting locality when a separate overlap analysis controls the combined union.

Positive-side overlap also needs accounting. If each family satisfies `A_d` and all oracle variables are retained separately, the combined family satisfies the upper bound `A_{Rd}`. Sharing or identifying compatible oracle rectangles may improve that bound, but requires a specified construction. Locality control alone does not preserve the constant-`d` lower-bound regime.

After any amplification, transfer to the source measure gives

```text
mu_on,total <= mu_nc,total / r_{n,k},
```

with `r_{n,k}>1/2` in the targeted parameter range. Thus a proved final `mu_nc,total<=1/50` suffices for the source threshold `mu_on,total<1/16`, provided robust correctness and the relevant `A_d` bound also hold.

## 7. Average-pair error is weaker still

A guarantee such as

```text
Pr_{(u,v)~nu,r}[protocol error] <= epsilon
```

averages over both pairs and randomness. It does not imply a uniform per-pair error bound. Rare pairs may have error probability one while the global average remains small.

A valid route must supply, with the appropriate robustness and model guarantees, one of:

1. a uniform pointwise or per-pair error bound and a valid composition rule;
2. deterministic average error below the least-atom threshold;
3. a structural cleanup lemma exploiting the geometry of the error set;
4. a lower bound that accepts distributional error.

## 8. Consequence for the audit program

The audit-to-influence theorem gives an average statement under a named product measure. It does not provide the uniform robust guarantee required here.

The missing bridge remains:

> Convert average orientation defect or audit error into pointwise robust separation, with explicit bounds on circuit size, union locality, and positive-side oracle overlap.

The majority calculation supplies a conditional route once its stronger hypotheses hold. It does not establish them, and a loose upper bound on locality growth is not an impossibility theorem for cleanup.

## 9. Source and status

The relevant source is Krajicek--Oliveira, [Theorem 2](https://arxiv.org/html/1704.06241v3#S1.Thmtheorem2), with the hard sets and oracle semantics in Section 2 of the [paper](https://arxiv.org/abs/1704.06241). Its locality threshold is `1/16`, and the lower bound is `n^{Omega(sqrt(k)/d)}` under `A_d`.

The finite integrality, amplification, cardinality, and union-bound statements above are mathematical sufficient conditions. The exact source-distribution conversion is established separately. An efficient robust hybrid cleanup for unrestricted circuits remains open.
