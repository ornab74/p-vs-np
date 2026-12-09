# Low-Locality Rainbow Rectangles Can Require Hard Monotone Oracles

## Status and purpose

This note gives an explicit limitation of oracle elimination. A single rectangle
can have very small locality and satisfy `A_1`, while every ordinary monotone
circuit implementing its oracle promise has superpolynomial size in a suitable
growing-parameter family.

The argument is an elementary restriction to the published monotone CLIQUE
hard sets. The lower bound is inherited from the cited theorem, not a new
unrestricted lower bound. No assumption about small unrestricted circuits is
used or established.

The negative side here requires the anchor vertices to receive **distinct**
colors. This differs from the monochromatic-anchor rectangles eliminated in
[HYBRID_CLO_PROTOCOL_CONTRACT.md](HYBRID_CLO_PROTOCOL_CONTRACT.md). For this
rainbow rectangle, no single edge is a common separating coordinate.

## 1. The rectangle

Fix integers `n>k>=3` and a vertex set `S subseteq [n]` of size `s`, where

```text
0 <= s <= k-2.
```

The case `s=0` is an identity-projection boundary case. The small-locality
applications use `s>=1`.

Let `q=k-1` and use positive clique graphs

```text
U_{n,k} = {K_B : B subseteq [n], |B|=k}.
```

Let `V_on` contain complete exactly-`q`-partite graphs, equivalently graphs
`G(chi)` from surjective colorings `chi:[n]->[q]`. Let `V_nc` instead allow
all nonconstant such colorings, as in earlier repository calculations.

Define

```text
U_S = {K_B in U_{n,k} : S subseteq B},
V_S^on = {G(chi) in V_on : chi is injective on S},
V_S^nc = {G(chi) in V_nc : chi is injective on S}.
```

Injectivity on an empty set or a singleton is vacuous. For larger `S`, it means
that `G(chi)[S]` is a clique. Thus the definition depends only on the graph,
not on the names of the colors.

The rectangle is `R_S=U_S x V_S`, with the chosen negative domain named
explicitly. Since positives contain a `k`-clique and negatives are at most
`k-1` partite, the two sides are monotonically separable.

## 2. Locality and overlap

Under the product of uniform positive cliques and either named coloring
distribution,

```text
mu(R_S) = p_U(n,k,s) * p_V(n,k,s),
p_U(n,k,s) = binom(n-s,k-s)/binom(n,k) = (k)_s/(n)_s.
```

Here `(a)_s` is the falling factorial, and `0<=p_V<=1`. Consequently,

```text
mu(R_S) <= (k)_s/(n)_s <= (k/n)^s.
```

The final inequality follows factor by factor from
`(k-i)/(n-i)<=k/n` for `0<=i<s` and `k<=n`.

A family containing only this rectangle satisfies `A_1` immediately: every
positive belongs to at most one positive oracle side. This is a statement
about a singleton rectangle family, not about a family of all choices of `S`.

### Exact finite probabilities

Under uniform nonconstant colorings,

```text
p_V^nc = ((q)_s q^(n-s) - q*1[s<=1]) / (q^n-q).
```

There are `(q)_s` ways to color `S` injectively and `q^(n-s)` ways to color its
complement. Globally constant colorings qualify exactly when `s<=1`, which
explains the subtraction.

For surjective colorings define

```text
Z(n,q) = sum_{j=0}^q (-1)^j binom(q,j) (q-j)^n
       = q! StirlingSecond(n,q).
```

After choosing the `s` distinct colors on `S`, each of the other `q-s` colors
must occur somewhere outside `S`; the already used colors may also occur
there. Inclusion-exclusion gives

```text
p_V^on = (q)_s / Z(n,q)
         * sum_{j=0}^{q-s} (-1)^j binom(q-s,j) (q-j)^(n-s).
```

The locality upper bound above does not require estimating either expression.

## 3. No common separating input edge

Because `n>k`, the edges present in every graph in `U_S` are exactly the pairs
inside `S`. Indeed, any vertex outside `S` can be omitted by a `k`-set that
still contains `S`, so no other edge is common to all positives.

Every negative in `V_S` contains all the edges inside `S`, since the colors
on `S` are distinct. Therefore no input edge is simultaneously present on
every `U_S` input and absent on every `V_S` input.

This rules out the single-literal elimination used for monochromatic anchors.
The next theorem gives a stronger lower bound against arbitrary monotone
implementations.

## 4. Residual-clique projection

Write

```text
N=n-s,   K=k-s,   q'=K-1=q-s,
T=[n] \ S.
```

Identify the `N` vertices of a residual graph `G` with `T`. Define `rho_S(G)`
on `[n]` by:

1. retaining the edges of `G` inside `T`;
2. setting every edge inside `S` to one;
3. setting every edge between `S` and `T` to one.

Thus `rho_S(G)` is the graph join `K_S join G`. It is a monotone projection
obtained only by fixing graph-edge variables to constants.

### Theorem: every monotone implementation inherits residual hardness

Let `h` be a total monotone Boolean function on graph-edge bits with

```text
h(u)=1 for every u in U_S,
h(v)=0 for every v in V_S^on.
```

Then `h(rho_S(G))` separates `U_{N,K}` from `V_{N,K}` with exactly `K-1`
nonempty parts. The same conclusion holds if `h` rejects the larger side
`V_S^nc`.

At the boundary `K=2`, the residual negative domain means the single edgeless
one-part graph. The quantitative source lower bound below is used only for
`K>=5` in its stated parameter range.

#### Proof: positives

For a residual positive graph `G=K_B`, where `B subseteq T` and `|B|=K`,

```text
K_{S union B} <= rho_S(K_B)
```

coordinatewise. The left-hand graph lies in `U_S`, because
`|S union B|=s+K=k`. Monotonicity therefore gives

```text
h(rho_S(K_B)) >= h(K_{S union B}) = 1.
```

The image need not itself be a minimal positive clique graph: its additional
edges from `S` to `T\B` are why monotonicity is explicitly used here.

#### Proof: negatives

Let residual `G` be complete exactly-`q'`-partite. Give each vertex of `S` a
distinct new color, and use the residual graph's `q'` colors on `T`. The joined
graph then has exactly

```text
s+q' = k-1 = q
```

nonempty parts. Its coloring is injective on `S`, and its graph is precisely
`rho_S(G)`. Hence it belongs to `V_S^on subseteq V_S^nc`, and `h` rejects it.
This proves both versions. QED.

If a monotone circuit computes such an `h`, wiring the constants in `rho_S`
produces a residual separator with no increase in circuit size. Consequently
any lower bound for that residual separation is also a lower bound for every
monotone circuit implementing the original oracle promise.

The use of a total monotone implementation is intentional. An abstract local
oracle in the CLO model can be specified only on a hard domain and carries
no ordinary-circuit size charge. This theorem concerns the cost of replacing
that oracle by an actual monotone circuit, which is total by construction.

## 5. A quantitative superpolynomial family

Krajicek--Oliveira's [Theorem 2](https://arxiv.org/html/1704.06241v3)
implies that ordinary monotone circuits separating `U_{N,K}` from `V_{N,K}`
have size `N^{Omega(sqrt(K))}` for `5<=K<=N^(1/4)`: use the theorem with no
oracle inputs, locality zero, and vacuous `A_1`.

For every integer `r>=5`, choose

```text
n=(2r)^4,   k=2r,   s=r.
```

Then `N=n-r`, `K=r`, and `r^4<=n-r`, so the residual parameters satisfy the
published range. For this single rectangle,

```text
mu(R_S) <= (k/n)^s = (8r^3)^(-r),
A_1 holds,
monotone implementation size >= (n-r)^{Omega(sqrt(r))}.
```

As `r` grows, locality is smaller than every fixed inverse polynomial in `n`,
while the monotone implementation lower bound is superpolynomial in both `n`
and the original edge-encoding length `binom(n,2)`.

The positive side contains exactly `binom(n-r,r)` cliques. The negative side
contains at least `StirlingSecond(n-r,r-1)` different graphs, because the
negative projection in Section 4 is injective. Both sides are large; this does
not contradict elimination for polynomially many explicitly listed positives.

## 6. Consequence for the research program

Low locality, one rectangle, and bounded positive overlap do not guarantee an
inexpensive monotone implementation for each oracle promise. Rainbow
rectangles supply a concrete family for which such implementations inherit
known monotone hardness.

This also does not construct a small CLO for the full CLIQUE hard sets: one
rectangle only specifies one oracle's forced values. A complete construction
still needs an outer monotone circuit robust under every admissible oracle
interpretation and must account for the whole family of oracle rectangles.

The theorem supplies no upper bound on unrestricted circuits and no separation
of NP from P/poly. It is a restricted oracle-implementation lower bound obtained
by an explicit projection to an established monotone lower bound.

For a construction that partitions positive cliques by their first `s` vertices,
the cell `S={1,...,s}` is exactly `U_S`: every other vertex has a larger label.
Thus the projection applies to that canonical cell as well. For an arbitrary
other partition cell, its positive side may be a proper subset of `U_S`; the
lower bound must not be transferred to that smaller promise without checking
the residual positive inputs again.

## 7. Finite verification

Run:

```bash
python tools/verify_rainbow_rectangle.py
```

The verifier enumerates finite positive and coloring hard sets, including
non-prefix choices of `S`. It checks exact locality against the counting
formulas, the lack of a common separating edge, and every positive/negative
projection obligation in the selected domains. It also checks the identity
for the canonical monotone clique-containing-`S` function on every residual
graph in those domains. The `s=0` and `s=1` boundary cases are included.

Separate integer checks verify the proposed growing-parameter choices lie in
the cited lower-bound range. The small enumerations do not establish an
asymptotic lower bound; that conclusion uses the projection proof and the
published theorem.
