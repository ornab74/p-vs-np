# Transfer to the Published CLO Hard Distribution

The repository's anchor calculations sample a uniformly random **nonconstant** coloring with `q=k-1` available colors. The published arbitrary-depth CLO lower bound uses colorings that use **all q colors**. These are different distributions and different negative hard sets.

This note proves the transfer needed to use that lower bound. It includes oracle robustness: conditioning the probability measure alone would not justify narrowing the oracle promises.

## 1. Exact source theorem and the two domains

Let `n` be the number of graph vertices, `k` the clique size, and `q=k-1`. Define

```text
U = {K_B : B subseteq [n], |B|=k}.
```

For a coloring `chi:[n]->[q]`, let `G(chi)` contain exactly the edges whose endpoints have different colors. Define

```text
V_nc = {G(chi) : chi uses at least two colors},
V_on = {G(chi) : chi uses all q colors}.
```

Thus `V_on subseteq V_nc`. Write `D_nc` for the product of uniform `U` and the graph distribution induced by a uniform nonconstant coloring. Write `D_on` for the analogous product conditioned on surjectivity.

Krajicek--Oliveira, [Theorem 2](https://arxiv.org/html/1704.06241v3#S1.Thmtheorem2), states that for

```text
5 <= k <= n^(1/4),
```

a monotone CLO separating `U` and `V_on`, of locality at most `1/16` and satisfying `A_d`, has size

```text
n^{Omega(sqrt(k)/d)}.
```

Here `A_d` means that the intersection of every `d+1` positive oracle sides is empty, equivalently that each positive hard input belongs to at most `d` positive sides. The circuit must be correct on every hard input for **every** monotone interpretation of its oracle inputs satisfying their designated positive and negative promises. Section 2 of the [paper](https://arxiv.org/abs/1704.06241) defines the surjective-coloring measure and this robustness requirement explicitly.

## 2. Exact counts and conditioning probability

Let `S(n,r)` denote a Stirling number of the second kind, the number of partitions of `[n]` into `r` nonempty unlabeled parts. A complete multipartite graph uniquely determines these parts. Consequently,

```text
|U|    = binom(n,k),
|V_on| = S(n,q),
|V_nc| = sum_{r=2}^q S(n,r).
```

There are `q! S(n,q)` surjective colorings and `q^n-q` nonconstant colorings. Hence the exact conditioning probability is

```text
r_{n,k}
  = Pr[surjective | nonconstant]
  = q! S(n,q) / (q^n-q).
```

The letter `r_{n,k}` denotes a probability here, not a number of parts.

Every graph in `V_on` has exactly `q!` labeled colorings, so its induced distribution is uniform. A graph in `V_nc` having `j` nonempty parts has `(q)_j=q!/(q-j)!` labeled colorings. Therefore the induced measure on `V_nc` is generally **not uniform** over graphs. Uniform-coloring probabilities must not be replaced by unweighted graph counts.

## 3. Locality transfer

Let the original oracle rectangles be

```text
U_i x V_i,   U_i subseteq U,   V_i subseteq V_nc,
```

and let `E` be their union. Restrict their negative sides to

```text
V'_i = V_i intersect V_on.
```

The restricted union is `E' = E intersect (U x V_on)`. Since `D_on` is exactly `D_nc` conditioned on the negative graph using all `q` colors,

```text
mu_on
  = D_on(E')
  = D_nc(E intersect (U x V_on)) / r_{n,k}
  <= mu_nc / r_{n,k}.
```

This inequality holds for every event `E`, without independence between its rectangles. The positive sides do not change, so condition `A_d` is preserved with the same `d`.

## 4. Robustness survives the restriction

Reducing `V_i` to `V'_i` removes oracle constraints and can, in general, introduce new allowed interpretations. We must show that every newly allowed interpretation extends to an interpretation admitted by the original CLO.

### Extension lemma

Suppose `g:U union V_on -> {0,1}` is monotone, equals one on `U_i`, and equals zero on `V_i intersect V_on`. Define

```text
g_tilde(x) = g(x)  for x in U union V_on,
g_tilde(x) = 0     for x in V_nc \ V_on.
```

Then `g_tilde` is monotone on `U union V_nc` and satisfies the original promises `g_tilde(U_i)=1` and `g_tilde(V_i)=0`.

### Proof

The only possible new violation of monotonicity would have an old point `a` below an added point `b`, with `g(a)=1` and `g_tilde(b)=0`. Such a comparison cannot occur.

- If `a in U`, then `a` contains a `k`-clique. Every `b in V_nc` is at most `q=k-1` partite, so it cannot contain `a` as a subgraph.
- If `a in V_on`, then its `q` nonempty parts give clique number exactly `q`. An added graph `b in V_nc \ V_on` has fewer than `q` nonempty parts, hence clique number strictly smaller than `q`. It cannot contain `a` as a subgraph either.

Graph containment is the coordinatewise order on edge bits. Thus no old point is below an added point. Comparisons in the other direction are harmless because the added point has value zero. All added points have the same value, and old-old comparisons were already monotone. The promises hold by construction.

If the original model requires total monotone functions on the full edge cube rather than functions only on the hard domain, extend further by upward closure:

```text
g_hat(x)=1 iff some a in U union V_nc satisfies
                  g_tilde(a)=1 and a <= x.
```

This is a total monotone extension and agrees with `g_tilde` on the hard domain.

### Consequence for a robust CLO

Apply the extension independently to each restricted oracle interpretation. Original robust correctness then gives the correct circuit output at every point of `U union V_on`, with the same oracle values there. Thus the restricted CLO is robust for **all** interpretations allowed by the narrowed promises. Circuit size is unchanged; the proof needs no efficient algorithm for computing the oracle extensions.

This is a conditional preservation result. It assumes that a robust CLO over `U union V_nc` has already been constructed. It does not provide the missing construction from an unrestricted circuit.

## 5. Quantitative bound in the published parameter range

For a completely uniform coloring, the union bound over omitted colors gives

```text
Pr[not surjective] <= q(1-1/q)^n <= q exp(-n/q).
```

Since surjectivity implies nonconstancy,

```text
r_{n,k} = Pr[surjective]/Pr[nonconstant]
        >= Pr[surjective]
        >= 1-q(1-1/q)^n.
```

In the range `5 <= k <= n^(1/4)`, one has `n>=k^4` and `q=k-1<k`. Hence

```text
q exp(-n/q) < k exp(-k^3) < 1/2.
```

The final inequality follows, for example, from `exp(k^3)>=1+k^3>2k`. Therefore

```text
r_{n,k} > 1/2.
```

If the original rectangle union has `mu_nc <= 1/50`, then

```text
mu_on <= mu_nc/r_{n,k} < 1/25 < 1/16.
```

Together with the robustness lemma and unchanged `A_d`, all distribution-related hypotheses of the published theorem are met. The resulting lower bound is

```text
size >= n^{Omega(sqrt(k)/d)}.
```

For this to be superpolynomial in `n`, the parameter choice must make `sqrt(k)/d` unbounded. A constant `d` with growing `k` suffices; arbitrary growth of `d` does not.

## 6. What this closes and what it leaves open

This note closes the mismatch between the repository's nonconstant-coloring measure and the source's surjective-coloring measure. It also proves the necessary preservation of robust oracle semantics and positive-side overlap.

It does not prove that every small unrestricted circuit admits a small robust CLO, that a small reversed-pair set has a suitable polynomial rectangle cover, or that hybrid cleanup preserves the required bounds. Those are the substantive representation obligations recorded in the theorem ledger.

## 7. Finite verification

Run

```bash
python tools/verify_distribution_transfer.py
```

The standard-library verifier checks exact rational coloring probabilities against Stirling-number formulas, the graph-labeling multiplicities, and event conditioning on several small domains. It also enumerates all candidate oracle valuations for an auxiliary `n=4,k=4` example, retains every monotone valuation, extends each by zero on omitted negative graphs, and checks both partial-domain and full-cube monotonicity. That example is explicitly outside the source theorem's asymptotic range; it tests the extension construction, not the lower bound. Separate exact-integer checks exercise the probability bounds at three parameter choices inside the stated range.

These finite checks verify formulas and implementations on their displayed domains. The general transfer and lower-bound applicability follow from the proofs and the cited source theorem, not from enumeration.

## 8. Follow-on constant-fixing approximation

[ORACLE_CLOSURE_LOCALITY.md](ORACLE_CLOSURE_LOCALITY.md) uses the extension
lemma above to transfer an ordinary monotone approximation back to the original
nonconstant domain. Keeping retained negative weights unnormalized gives

```text
error_nc <= delta + min(r_{n,k}, sqrt(R*mu_retained))
         <= min(1, delta + sqrt(R*mu_nc)),
delta = 1-r_{n,k}.
```

Here error is the sum of positive and negative conditional error probabilities,
and `mu_retained` is the original product mass of the rectangle union on onto
negatives. This is a consequence for a supplied robust CLO. It does not replace
the exact-separation lower bound above or its circuit-construction hypothesis.
