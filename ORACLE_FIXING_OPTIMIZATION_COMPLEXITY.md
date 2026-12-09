# Actual-Error Oracle Fixing Can Encode Vertex Cover

## Scope and relationship to the minimum-cut theorem

[ORACLE_FIXING_SIMULATION.md](ORACLE_FIXING_SIMULATION.md) gives a polynomial
algorithm, on explicitly listed finite domains, for the best rectangle-only
error certificate obtained by fixing local oracles to constants. That optimum
need not equal the smallest **actual** error of the supplied circuit.

This note proves that exact actual-error threshold optimization is NP-complete,
even for robust monotone CLOs with antichain hard domains, uniform measures,
and positive overlap `A_1`. It gives an explicit polynomial reduction from
Vertex Cover, called Node Cover in Karp's
[*Reducibility among Combinatorial Problems* (1972)](https://doi.org/10.1007/978-1-4684-2001-2_9).
The reduction and its scope are written out; no novelty claim is made.

The constructed domains are one-hot vectors, **not** the source CLIQUE graph
domains. A different ordinary monotone circuit separates them easily. The
result concerns choosing constants in a supplied DAG and exact rational error
thresholds. It does not prove a lower bound against all equivalent circuits,
hardness of constant-additive approximation, or `P != NP`.

## 1. The explicit decision problem

The input consists of:

- two nonempty finite hard sets `U,V subseteq {0,1}^N`, written explicitly;
- a finite monotone AND/OR DAG `D(x,y_1,...,y_R)`, with ordinary inputs and
  constants allowed;
- explicitly listed oracle promise rectangles `U_i x V_i`;
- separately normalized nonnegative rational distributions `p,q` on the hard
  sides, and a rational threshold `t`.

Require monotone separability of the hard sides and robust correctness of the
supplied CLO for its exact promises. Invalid specifications are rejected. The
question is whether there is `c in {0,1}^R` with

```text
err_D(c) = Pr_{u~p}[D(u,c)=0] + Pr_{v~q}[D(v,c)=1] <= t.
```

The error convention is a **sum** of conditional errors. Equal-prior
classification error is half this sum. Input points and rational numbers are
written out, rather than supplied through succinct enumeration oracles.

The constants need not satisfy the original oracle promises. The object being
evaluated is the ordinary circuit `D(x,c)` and its actual error; it is not
asserted to remain a robust CLO for those promises after substitution.

### Membership in NP

A certificate is the `R`-bit vector `c`. Check the supplied finite instance,
including robustness, using the extremal criterion in
[ROBUST_CLO_CHARACTERIZATION.md](ROBUST_CLO_CHARACTERIZATION.md). This takes
polynomial time in the explicit domain, DAG, promise and rational encodings.
Evaluate `D(x,c)` once at each hard point and sum the indicated rational
weights. Exact threshold comparison is polynomial in those encodings as well.

Thus the decision problem is in NP. The same argument applies if separate
antichains, `A_1`, and uniform distributions are required as additional
input restrictions: these properties are directly checkable from the lists.

## 2. Uniform-distribution reduction

Take a simple undirected Vertex Cover instance with vertex set `[n]`, `m>=1`
edges, and target `0<=K<=n`. The restrictions `n>=2`, `m>=1`, and this range of
`K` omit only trivial cases. The graph need not be connected and may have
isolated vertices.

Put

```text
L=n(m+1),   N=m+L.
```

Use one coordinate for each positive edge selector and `L` further coordinates
for negative selectors. Every hard input is a distinct unit vector:

```text
u_e = unit vector at the edge-selector coordinate e,  e in E(G);
v_i = unit vector at negative coordinate i,             1<=i<=n;
w_j = unit vector at a remaining negative coordinate,  1<=j<=nm.
```

The `v_i` are active negatives; the `w_j` are dummy negatives. Take

```text
U={u_e : e in E(G)},
V={v_1,...,v_n,w_1,...,w_nm},
p(u_e)=1/m,
q(v)=1/L for every v in V.
```

All points in `U union V` have weight one and are distinct, so their union is
an antichain. In particular, the two sides are monotonically separable.

### Outer DAG and promises

Use one oracle `y_i` for every graph vertex. For each edge `e={a,b}`, choose
one endpoint `a(e)` deterministically, for example the smaller numbered one.
Set

```text
U_i = {u_e : a(e)=i},
V_i = {v_i}.
```

The positive sides are disjoint and cover `U`; some may be empty. Therefore
the promises satisfy `A_1`.

Write `x_e` for the positive edge-selector variable and `z_i` for the active
negative selector. Define

```text
D(x,y) = OR_{e={a,b}} [x_e AND (y_a OR y_b)]
         OR OR_{i=1}^n [z_i AND y_i].
```

The dummy negative coordinates have no output branch. Every displayed gate is
monotone. The reference binary DAG has `4m+4n-1` nodes: `m+n` ordinary input
sources, `n` oracle sources, `2m+n` branch gates, and `m+n-1` joining OR gates.
Its declared input width is `N`; unused dummy coordinates require no source
nodes in the circuit.

### Robust correctness

At `u_e`, exactly the branch for edge `e={a,b}` is active. Its assigned-endpoint
oracle `y_{a(e)}` is forced to one, so the branch accepts for every admissible
interpretation of the other endpoint's oracle.

At `v_i`, only the branch `z_i AND y_i` is active, and its oracle is forced to
zero. At every dummy negative, all branch selectors are zero.

The promises admit monotone total functions. For example,

```text
f_i(x)=OR_{u_e in U_i} x_e
```

accepts its positive promises and rejects every negative unit vector. Empty
`U_i` gives the constant-zero function. The argument above proves correctness
for all admissible choices, not merely for these explicit examples.

### Exact locality

Each positive is in exactly one rectangle, whose negative side is one active
negative of weight `1/L`. Thus

```text
mu = sum_i p(U_i) q({v_i}) = 1/L = 1/[n(m+1)].
```

The rectangle count is `R=n`, giving `R*mu=1/(m+1)`. Locality decreases with
the graph size; `A_1` holds throughout.

## 3. Actual error is the Vertex Cover objective

For any constants `c`, let

```text
S={i:c_i=1}.
```

The output at positive `u_e`, for `e={a,b}`, is `c_a OR c_b`. It is wrong
exactly when neither endpoint belongs to `S`. The output at active negative
`v_i` is `c_i`, and dummy negatives are always correctly rejected. Therefore

```text
err_D(c) = uncovered_edges(S)/m + |S|/L.
```

Set the decision threshold to `t=K/L`. If `S` is a vertex cover of size at
most `K`, its error is `|S|/L<=K/L`.

Conversely, any uncovered edge causes error at least `1/m`. But

```text
K/L <= n/L = 1/(m+1) < 1/m.
```

Thus error at most `K/L` is possible only when `S` covers every graph edge.
In that case the error inequality reduces to `|S|<=K`. Hence

```text
G has a vertex cover of size <=K
  iff some constant assignment has actual error <=K/L.
```

The width `N=m+n(m+1)`, explicit hard sets, circuit and promises all have
polynomial encoding length in the graph input. This is a deterministic
polynomial many-one reduction. Together with membership in NP, it proves
NP-completeness, already under uniform measures, antichain hard domains,
and `A_1`.

The exact minimum actual error is `vc(G)/L`, where `vc(G)` denotes the minimum
vertex-cover cardinality. Every non-cover costs more than the feasible choice
of all vertices, so a minimum-error assignment is always a vertex cover.

## 4. Why the certificate minimum cut remains easy

Let `a` be the number of vertices receiving at least one assigned edge, so
`U_i` is nonempty for exactly `a` indices. Every nonempty rectangle is a
disjoint positive star ending at its own negative `v_i`. Its two side costs
are

```text
p(U_i)=|U_i|/m >=1/m,
q({v_i})=1/L <1/m.
```

The certificate minimum cut chooses the negative side of every such star,
giving cost `a/L`. Selecting all assigned endpoints is a vertex cover, but it
need not be a minimum one.

For the three-vertex graph with edges `{0,2}` and `{1,2}`, choosing the smaller
endpoint assigns its two positives to vertices zero and one. Here `L=9`:

| Quantity | Value |
|---|---:|
| Union locality | `1/9` |
| Minimum rectangle-only certificate | `2/9` |
| Minimum actual error, obtained by selecting vertex two | `1/9` |

More generally, a star with its center assigned the largest label has
certificate cost `(n-1)/L` but actual optimum `1/L`. The ratio is `n-1`.
The alternative endpoint oracle can make a circuit correct where its own
rectangle-only sandwich certificate permits an error.

This difference does not invalidate the cut certificate: it remains a proved
upper bound on the chosen circuit's error. It explains why computing that
certificate is not the same optimization problem as minimizing actual error.

## 5. A compact weighted version with exponentially small locality

Instead of `nm` dummy negatives, keep one dummy. The width is now `N=m+n+1`.
Keep uniform positive weights and choose any rational

```text
0<epsilon<1/m.
```

Give each active negative weight `epsilon/n` and the single dummy weight
`1-epsilon`. Both hard-side measures remain full-support probabilities.
The circuit, promises, robustness and `A_1` proof are unchanged. Now

```text
mu=epsilon/n,
err_D(c)=uncovered_edges(S)/m + epsilon*|S|/n.
```

Threshold `epsilon*K/n` is equivalent to Vertex Cover by the same strict
penalty inequality. Taking

```text
epsilon=2^{-(n+m+1)}=2^{-N}
```

uses only polynomially many bits and makes locality `2^{-N}/n`. This proves
NP-hardness of exact rational threshold optimization even in this very small
locality family. It does not assert hardness of finding a circuit with a fixed
constant additive accuracy: selecting every vertex already has error
`epsilon`, which may be extremely small.

## 6. What this does and does not obstruct

The ordinary monotone circuit

```text
F(x)=OR_{e in E(G)} x_e
```

separates the entire constructed hard domain exactly and has only `2m-1`
nodes in the binary source-counting convention. Thus the reduction does not
make the underlying separation problem require large circuits. It encodes a
hard selection problem in a particular supplied outer DAG.

The result also does not transfer to the repository's CLIQUE hard distribution
without a further reduction. It uses explicit one-hot domains and, in Section
5, an intentionally chosen nonuniform negative measure.

NP-completeness is not a proof that no polynomial algorithm exists. Such a
conclusion would require resolving `P` versus `NP`. Here it identifies the
extra computational problem introduced by replacing certificate optimization
with exact actual-error optimization.

The known minimum-cut algorithm remains useful and proved. Improved semantic
choices may be available for special circuits, but a generic exact optimizer
would also solve the Vertex Cover instances above. No approximation-hardness
claim or unrestricted circuit lower bound is inferred.

## 7. Finite verification

Run `python tools/verify_fixing_optimization_complexity.py`. The reference suite
constructs the actual DAG and promises, checks robustness with the complete
checker, verifies `A_1` and exact union locality, and evaluates every constant
assignment in its displayed small cases.

The uniform cases include every nonempty labeled graph on two, three, and four
vertices: 71 graph instances, 1,068 constant assignments, and all 346 thresholds
`K=0,...,n`. The weighted cases use two exact weight choices on each of six
specified graphs: 12 instances, 216 assignments, and 58 thresholds. Each case
compares the circuit-derived error with the graph formula and independently
enumerates vertex covers. It also checks the certificate optimum, the easy
different separator, the explicit gap example, and invalid construction inputs.

These finite tests verify the reduction's implementation. The NP-completeness
claim follows from the all-input reduction and membership argument above,
using the cited standard NP-completeness of Vertex Cover.
