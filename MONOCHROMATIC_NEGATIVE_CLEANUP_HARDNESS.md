# A Rare Monochromatic Negative Family Can Require a Hard Safe Filter

## Scope and relation to earlier results

An exact cleanup step may use a monotone filter that rejects selected negative
inputs while preserving **every** positive hard input. This note gives an
explicit rare negative family for which every such filter inherits a known
monotone CLIQUE lower bound, including filters with arbitrary DAG sharing.

The argument is a vertex-duplication projection to an established restricted
lower bound. It does not establish an unrestricted circuit lower bound, produce
a small complete CLO, or assume that a cheap base approximation exists before
cleanup. No novelty claim is made for the projection principle.

The promise here differs from the inexpensive monochromatic anchors in
[HYBRID_CLO_PROTOCOL_CONTRACT.md](HYBRID_CLO_PROTOCOL_CONTRACT.md). That note's
positive side consists only of cliques containing the anchor. The present
filter must accept **all** positive cliques. This change prevents substitution
by an internal anchor edge.

## 1. Hard sets and the negative family

Fix integers `3<=k<n`, set `q=k-1`, and choose a nonempty vertex set
`S subseteq [n]` of size `s`, subject to

```text
1 <= s <= n-k+1.
```

Write `N=n-s+1`, so `N>=k`. The finite projection theorem includes the boundary
`N=k`; the quantitative lower bound below uses the stricter published range.

Let

```text
U_{n,k} = {K_B : B subseteq [n], |B|=k}.
```

Use either negative domain:

- `V_on`: complete graphs with exactly `q` nonempty parts, induced by uniform
  surjective `q`-colorings;
- `V_nc`: complete multipartite graphs induced by uniform nonconstant
  `q`-colorings, which may use fewer than `q` colors.

Define

```text
B_S^on = {G(chi) in V_on : chi is constant on S},
B_S^nc = {G(chi) in V_nc : chi is constant on S}.
```

The monochromatic condition is a graph property: `S` is contained in one part,
equivalently no edge is present inside `S`. The singleton rectangle family is

```text
R_S = U_{n,k} x B_S,
```

with its negative measure explicitly named. It satisfies `A_1`; every positive
belongs to exactly one positive oracle side.

A **safe negative filter** is a total monotone function `h` satisfying

```text
h(u)=1 for all u in U_{n,k},
h(v)=0 for all v in B_S.
```

This is precisely the guarantee needed when an exact repair ANDs the filter
into a circuit that already accepts some or all positives.

## 2. Exact locality and a bound without conditioning loss

Let `St(a,b)` denote a Stirling number of the second kind. Contract `S` to one
representative. A coloring constant on `S` is in bijection with a coloring of
the resulting `N=n-s+1` vertices, with surjectivity and nonconstancy preserved.
Therefore

```text
mu_on = Pr_on[B_S^on] = St(N,q)/St(n,q),
mu_nc = Pr_nc[B_S^nc] = (q^N-q)/(q^n-q).
```

The positive factor is one because the positive side is all of `U_{n,k}`.
There are exactly `St(N,q)` graphs in `B_S^on`. Every onto graph has `q!`
labeled colorings, so the graph and coloring ratios agree. In contrast, the
nonconstant graph measure is generally not uniform: the displayed formula
counts its coloring multiplicities, as required by
[SOURCE_DISTRIBUTION_TRANSFER.md](SOURCE_DISTRIBUTION_TRANSFER.md).

### Uniform upper bound

For either named measure,

```text
mu_on <= q^(1-s),
mu_nc <= q^(1-s).
```

To prove this, retain one chosen vertex of `S` and all vertices outside `S`.
Every onto coloring of those `N` vertices has `q^(s-1)` arbitrary extensions to
the removed vertices that remain onto. Thus the onto count at `n` is at least
`q^(s-1)` times the onto count at `N`. The same argument works for nonconstant
colorings. Divide the corresponding counts to obtain the inequalities.

This argument needs no estimate of the probability of surjectivity and has no
factor-two conditioning loss. At `s=1`, both localities equal one, as expected.

## 3. Duplicate a residual vertex into an independent set

Let the residual vertex set consist of a distinguished vertex `*` and all
original vertices outside `S`. It has `N` vertices. For a residual graph `G`,
construct `pi_S(G)` on `[n]` as follows:

1. Preserve every edge between vertices outside `S`.
2. Give every vertex of `S` the same neighbors outside `S` as `*` has in `G`.
3. Put no edges inside `S`.

Each original edge variable is replaced by either a residual edge variable or
the constant zero. The same residual variable can occur in several positions.
This is a monotone projection with repeated variables, not only a restriction
obtained by fixing variables.

Choosing one representative in `S` recovers `G` as an induced subgraph of the
image. Conversely, any clique in the image contains at most one vertex of `S`;
replacing that vertex by `*` gives a residual clique of the same size. Hence

```text
clique_number(pi_S(G)) = clique_number(G)
```

for every residual graph. The projection is injective on graphs. If `s=1`, it
is an identity up to the chosen vertex relabeling.

### Projection theorem for a safe filter

If a total monotone `h` accepts every point of `U_{n,k}` and rejects every point
of `B_S^on`, then

```text
G -> h(pi_S(G))
```

separates the residual source hard sets `U_{N,k}` and `V_{N,k}` with exactly
`q=k-1` nonempty parts. The same statement follows when `h` rejects the larger
side `B_S^nc`.

**Positive inputs.** A residual pure `k`-clique maps to a graph containing a
pure original `k`-clique: choose a representative of `S` if its vertex set
contains `*`, and otherwise keep its outside vertices. The image can have extra
edges incident to other copies of `*`. Since `h` accepts the contained positive
and is monotone, it accepts the image.

**Negative inputs.** Given a residual surjective `q`-coloring, give all vertices
of `S` the color of `*`. The resulting coloring remains surjective, is constant
on `S`, and its graph is exactly `pi_S(G)`. Thus the image lies in `B_S^on` and
is rejected. This proves the theorem. QED.

Substituting this projection into a monotone circuit for `h` cannot increase
size. Relabel input sources by residual variables or zero, merge repeated
sources, and retain the original gates and shared DAG edges. This accounts for
the source's convention of counting input nodes as well as internal gates.

## 4. Tiny locality with a superpolynomial filter lower bound

Krajicek--Oliveira's
[Theorem 2](https://arxiv.org/html/1704.06241v3#S1.Thmtheorem2) yields ordinary
monotone separator size `N^{Omega(sqrt(k))}` for `5<=k<=N^(1/4)`: use no oracle
inputs, locality zero, and vacuous `A_1`. The lower bound applies to arbitrary
monotone DAGs, allowing shared computations.

For each integer `r>=5`, take

```text
n=(2r)^4,  k=r,  s=r,  q=r-1,
N=n-r+1.
```

Then `k^4<=N`, so the residual problem is in the published range. Both named
negative measures satisfy

```text
mu(R_S) <= (r-1)^(1-r),
A_1 holds,
size of every total monotone safe filter >= (n-r+1)^{Omega(sqrt(r))}.
```

As `r` grows, the locality is smaller than every fixed inverse polynomial in
`n`, while the filter-size bound is superpolynomial in `n` and in the original
edge-encoding length `binom(n,2)`.

This lower bound concerns a standalone filter with the stated universal
positive guarantee. It does not assert that a given base circuit makes exactly
the errors `B_S`, or that such a base circuit has polynomial size.

## 5. Why this does not contradict anchor elimination

The two promises have different positive sides:

| Promise | Positive requirement | Negative requirement | Consequence |
|---|---|---|---|
| Earlier monochromatic anchor | Accept cliques containing `S` | Reject negatives monochromatic on `S` | Any edge inside `S` is a valid implementation when `s>=2`. |
| Present safe filter | Accept **all** positive cliques | Reject negatives monochromatic on `S` | Vertex duplication transfers residual CLIQUE hardness in the stated regime. |

Since `n>k`, no input edge is present in every positive clique. In particular,
an edge inside `S` fails the present positive guarantee on cliques omitting an
endpoint. The name of the negative event alone does not specify the oracle's
computational power; both promise sides matter.

## 6. The corresponding positive-repair obstruction

A safe positive correction for

```text
A_S = {K_B : S subseteq B}
```

must accept `A_S` and reject **all** source negatives. This is a stronger
negative guarantee than rejection only of the rainbow negatives in
[RAINBOW_RECTANGLE_HARDNESS.md](RAINBOW_RECTANGLE_HARDNESS.md). Its graph-join
projection therefore already proves residual `CLIQUE_{n-s,k-s}` hardness for
any such correction.

For the earlier family `n=(2r)^4,k=2r,s=r`, one has

```text
Pr_U[A_S] <= (8r^3)^(-r),
safe positive-correction size >= (n-r)^{Omega(sqrt(r))}.
```

Together the two projections show that either side can be a tiny exceptional
family while its standalone universally safe repair requires large monotone
circuits. These conclusions allow arbitrary DAG sharing; they do not rely on
counting terms or clauses in a particular implementation.

They also leave the main representation task open. A complete argument still
needs to obtain a suitably small robust representation from unrestricted
circuits, or a different unrestricted lower bound. The existence of one rare
oracle promise is not such a representation.

## 7. Finite verification

Run `python tools/verify_negative_cleanup_hardness.py`. The verifier uses exact
rational probabilities and explicitly enumerated finite hard sets. It checks
the onto and nonconstant locality formulas with coloring multiplicities, both
projection obligations, bijections between contracted and monochromatic
negative graphs, and clique-number preservation on every residual graph in the
selected small domains. Non-prefix anchors, `s=1`, and `N=k` are included.

Separate arithmetic checks place the displayed growing-parameter choices in
the source lower-bound range and verify the displayed locality upper bound.
They do not enumerate circuits or graphs at those enormous parameter values.
The asymptotic conclusion follows from the projection proof and the cited
theorem, not from the finite checks.
