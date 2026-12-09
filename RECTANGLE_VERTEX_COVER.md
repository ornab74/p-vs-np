# Weighted Rectangle Unions and Exact Side-Cover Bounds

## Status and scope

This note gives a self-contained weighted covering argument for the promise
rectangles used by the CLO program. It applies the classical maximum-flow /
minimum-cut principle; see Ford--Fulkerson,
[*Maximal Flow Through a Network* (1956)](https://doi.org/10.4153/CJM-1956-045-5).
The rectangle-density argument below is derived explicitly here. No claim of
novelty or of an unrestricted circuit lower bound is made.

The result concerns **explicit finite sets and nonnegative measures**. When the
two measures are probability distributions, their product mass is the usual
rectangle-union locality. Unnormalized measures, including subprobabilities and
repair-cost weights, are also allowed; the executable never normalizes them.

The companion [oracle-fixing note](ORACLE_FIXING_SIMULATION.md) applies the
cover to a supplied robust CLO. A minimum side cover is an optimal certificate
based on the rectangles alone. It is not necessarily an assignment minimizing
the actual error of a particular circuit, whose ordinary inputs and structure
can make the cover's bound loose.

## 1. Finite weighted model

Let `U,V` be finite sets, regarded as distinct sides even if their point labels
overlap. Let `p:U -> R_{>=0}` and `q:V -> R_{>=0}` be finite nonnegative measures,
with total masses

```text
P = sum_{u in U} p(u),   Q = sum_{v in V} q(v).
```

Choose an ordered list of `R` rectangles, allowing repetitions and empty sides:

```text
R_j = U_j x V_j,   U_j subseteq U,   V_j subseteq V.
```

Let their union and its product mass be

```text
E = union_{j=1}^R R_j,
mu = sum_{(u,v) in E} p(u)q(v).
```

Each pair is counted once in `mu`, irrespective of how many rectangles contain
it. Define a weighted vertex cover to be `A subseteq U,B subseteq V` such that

```text
E subseteq (A x V) union (U x B).
```

Its cost is `p(A)+q(B)`. Let `tau` be the minimum such cost. Empty spaces and
zero total mass are valid in this finite-measure formulation.

### Main theorem

For the above model,

```text
tau <= min(P, Q),
tau^2 <= R * mu.
```

In particular, for separately normalized probability distributions,

```text
tau <= min(1, sqrt(R * mu)).
```

No positive-overlap or negative-overlap hypothesis is required. If `R=0`, then
`E` is empty and `tau=mu=0`; the squared formulation remains valid without a
division by `R`.

## 2. Exact equivalence with selecting one side of each rectangle

For an orientation vector `c in {0,1}^R`, put

```text
A_c = union_{j:c_j=0} U_j,
B_c = union_{j:c_j=1} V_j.
```

These unions cover every rectangle, so `(A_c,B_c)` is a vertex cover of `E`.
Consequently, every such choice has cost at least `tau`.

Conversely, let `(A,B)` cover `E`. For each rectangle `U_j x V_j`, at least one
of the following must hold:

```text
U_j subseteq A,   or   V_j subseteq B.
```

Otherwise, choosing `u in U_j\A` and `v in V_j\B` gives an uncovered pair in
that rectangle. Choose `c_j=0` when its positive side is contained in `A`, and
`c_j=1` otherwise. Then `A_c subseteq A,B_c subseteq B`, so this orientation
has no larger cost. It follows that

```text
tau = min_{c in {0,1}^R} [p(A_c)+q(B_c)].
```

The unions matter: summing the individual side masses would count overlaps
multiple times and need not give this optimum. Empty sides cause no problem.
A rectangle with empty positive side may always be oriented toward that side.

This equality optimizes the **selected-side union certificate**. It makes no
claim about the actual semantic error of a circuit with these rectangles.

## 3. Maximum flow computes the exact cover

Build a directed network with a source `s`, one node for each `u in U`, one for
each `v in V`, and a sink `t`. Use capacities

```text
s -> u: p(u),
u -> v: M for every (u,v) in E,
v -> t: q(v),
```

where `M>min(P,Q)`, for example `M=min(P,Q)+1`.

Cutting all source edges costs `P`; cutting all sink edges costs `Q`.
Therefore a minimum cut has capacity at most `min(P,Q)` and cannot cut any
middle edge of capacity `M`.

If `Z` is its source side, define

```text
A = U \ Z,   B = V intersect Z.
```

No edge of `E` can go from `U\A` to `V\B`, since that would be a cut middle
edge. Thus `(A,B)` is a cover, and the cut capacity is exactly `p(A)+q(B)`.
Conversely, any cover gives the source-side cut

```text
{s} union (U\A) union B,
```

with this same capacity. The minimum-cut value is consequently `tau`.

By maximum-flow / minimum-cut, a maximum flow has value `tau`. Write its flow
on middle edges as `f(u,v)`. Flow conservation gives

```text
f(u,v) >= 0,   f(u,v)=0 outside E,
sum_v f(u,v) <= p(u),
sum_u f(u,v) <= q(v),
sum_{u,v} f(u,v) = tau.
```

The executable uses exact rational capacities and breadth-first augmenting
paths. The theorem itself also holds for arbitrary real nonnegative finite
measures; a maximum flow exists on this finite, bounded network.

## 4. The union-mass bound from a flow decomposition

Assign each nonzero flow edge to one rectangle containing it, for example the
first one. More generally, it may be split fractionally among such rectangles.
Let `f_j(u,v)` be the piece assigned to rectangle `j`, so

```text
sum_j f_j(u,v) = f(u,v),
f_j(u,v)=0 outside U_j x V_j.
```

Define its row and column marginal measures and total mass by

```text
alpha_j(u) = sum_v f_j(u,v),
beta_j(v) = sum_u f_j(u,v),
t_j = sum_u alpha_j(u) = sum_v beta_j(v).
```

Then `sum_j t_j=tau`, and the capacity constraints imply

```text
sum_j alpha_j(u) <= p(u),
sum_j beta_j(v) <= q(v).
```

For every pair `(u,v)`, nonnegativity gives the pointwise packing inequality

```text
sum_j alpha_j(u) beta_j(v)
  <= (sum_j alpha_j(u)) (sum_j beta_j(v))
  <= p(u)q(v).
```

Moreover, `alpha_j(u) beta_j(v)` can be nonzero only inside `U_j x V_j`.
Summing over all pairs therefore gives

```text
sum_j t_j^2
  = sum_{u,v} sum_j alpha_j(u) beta_j(v)
  <= sum_{(u,v) in E} p(u)q(v)
  = mu.
```

For `R>=1`, Cauchy--Schwarz now yields

```text
tau^2 = (sum_j t_j)^2 <= R sum_j t_j^2 <= R mu.
```

The covers `(U,empty)` and `(empty,V)` give `tau<=min(P,Q)`, completing the
theorem. The `R=0` case was already handled separately.

This proof uses the product mass of the **union**, not the sum of rectangle
masses. The pointwise packing inequality is what prevents an overlap factor
from appearing.

### Alternative covers of the same edge relation

The optimum `tau` depends only on `E,p,q`. If the same relation `E` has another
cover by `rho` rectangles, the flow can be decomposed over that cover instead,
giving `tau^2<=rho*mu` as well. Thus redundant or repeated supplied rectangles
need not determine the best theoretical bound. The reference API reports the
count of its supplied list; it does not find a smallest rectangle cover.

## 5. Sharpness and why locality alone is insufficient

For any integer `R>=1` and real `0<=epsilon<=1`, let each side have points
`0,1,...,R` with masses

```text
p(0)=q(0)=1-epsilon,
p(j)=q(j)=epsilon/R for 1<=j<=R.
```

Use the `R` disjoint singleton rectangles `({j},{j})`, `1<=j<=R`; point `0`
is isolated. A cover must select at least one endpoint of each pair. The two
endpoints have equal weight, so

```text
tau = epsilon,
mu = R*(epsilon/R)^2 = epsilon^2/R,
tau^2 = R*mu.
```

The square-root bound is therefore attained throughout this range. The example
has positive and negative overlap one. Its sharpness does not rely on large
overlap or an accumulation of repeatedly counted rectangle mass.

Taking `epsilon=1` and letting `R` grow gives `mu=1/R -> 0` but `tau=1`.
Consequently there is no upper bound on this cover cost, depending only on
locality and tending to zero with locality, when the rectangle count is
uncontrolled. This is a geometric obstruction; any claimed semantic lower bound
for a circuit must separately account for that circuit's behavior.

## 6. Exact reference API

`tools/verify_rectangle_vertex_cover.py` provides

```python
result = minimum_rectangle_cover(positive_weights, negative_weights, rectangles)
```

The first two arguments map integer point labels to nonnegative `int` or
`fractions.Fraction` weights. The rectangle argument is an ordered iterable of
pairs `(positive_side, negative_side)`. Point labels on opposite sides are
distinct network nodes even if their integer values coincide.

`CoverResult` supplies:

- `positive_cover`, `negative_cover`: the minimum-cut cover;
- `orientations`: one selected side per supplied rectangle, with `0` for its
  positive side and `1` for its negative side;
- `cost`: exact `tau`;
- `locality`: exact union product mass `mu`, a probability only when both
  measures are normalized;
- `rectangle_count`, `positive_mass`, `negative_mass`: the supplied `R,P,Q`;
- `flow`: an exact middle-edge maximum-flow witness.

The selected-side unions have the same minimum cost as the returned cover.
Their point sets can differ at zero-weight vertices. The implementation permits
empty domains, empty sides, duplicate rectangles and zero weights; it rejects
negative or floating-point weights and promises outside the supplied domains.
There is no implicit normalization, sampling, or floating-point square root.

The network has `|U|+|V|+2` nodes and at most `|E|+|U|+|V|` forward edges.
This is an explicit-domain algorithm. A succinct description of CLIQUE hard
sets can represent exponentially many such nodes; the construction does not
make their enumeration polynomial in the graph input length.

## 7. Finite verification

Run:

```bash
python tools/verify_rectangle_vertex_cover.py
```

The verifier compares the rational-flow result independently with exhaustive
weighted vertex-cover enumeration and exhaustive rectangle-side choices. Every
valid case also checks capacity feasibility, total flow, a rectangle flow
decomposition, the pointwise packing inequality, and the squared density bound.

| Finite family | Cases |
|---|---:|
| All multisets of up to three nonempty rectangles on a `2 x 2` domain | 220 families |
| Those families under 16 pairs of rational measures, including zero weights and unnormalized mass | 3,520 |
| All 512 graphs on a `3 x 3` domain, each under two measure pairs | 1,024 |
| Empty-domain, empty-side and zero-total cases | 5 |
| Sharp disjoint-rectangle examples | 16 |
| Invalid-input regressions | 6 |

All 4,565 valid cases pass, and all six invalid inputs are rejected. These
finite runs check the implementation. The general theorem follows from the
flow and packing argument above, and does not imply an unrestricted complexity
separation.
