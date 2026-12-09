# Shared Monotone Repair Can Beat an Exponential Literal-Cut Budget

## Purpose and scope

[ORACLE_FIXING_EXACT_CLEANUP.md](ORACLE_FIXING_EXACT_CLEANUP.md) bounds an exact
repair by charging separately for every positive term and negative clause.
That cut is optimal for its stated certificate. It need not approximate the
cost of a shared ordinary monotone circuit.

This note gives a fully explicit counterexample to treating that cut cost as
a general circuit lower bound. The hard sets are the two adjacent Hamming
layers for a **threshold function**, not the CLIQUE graph hard sets. There is
a polynomial-size robust CLO with one oracle and exponentially small locality.
Its literal-based repair cut has exponential cost, while a polynomial-size
shared repair computes the threshold function exactly.

Even the safe terms and clauses on this domain are individually rigid. Thus
certificate rigidity, large cut cost, and tiny locality do not by themselves
imply ordinary monotone circuit hardness. The distinction is needed when using
[CLIQUE_REPAIR_CERTIFICATE_RIGIDITY.md](CLIQUE_REPAIR_CERTIFICATE_RIGIDITY.md).
No claim of novelty is made for the elementary threshold dynamic program.

## 1. The adjacent-layer hard sets

Fix integers

```text
N>k>=2,  1<=s<=k-1,
S subseteq [N],  |S|=s.
```

Write `T_{I,t}(x)` for the monotone function saying that at least `t` input bits
in `I` equal one. Let

```text
U = {u in {0,1}^N : |u|=k},
V = {v in {0,1}^N : |v|=k-1}.
```

Use the uniform probability distribution on each side. Each side is an
antichain, and no positive lies below a negative. Their union need not be an
antichain; separate antichains are all the fixing theorem requires.

Choose the positive and negative oracle promises

```text
A = {u in U : all coordinates in S equal one},
B = {v in V : all coordinates in S equal one}.
```

These are nonempty for the displayed parameters. One oracle uses `A x B`.

## 2. A polynomial-size robust outer circuit

Define an ordinary monotone base and guard by

```text
C_base(x) = OR_{i in S} T_{[N]\{i},k}(x),
G_S(x) = AND_{i in S} x_i.
```

The outer CLO is

```text
D(x,y) = C_base(x) OR (G_S(x) AND y).
```

On a positive of weight exactly `k`, `C_base` accepts precisely when at least
one coordinate in `S` is zero. Thus it accepts `U\A` and rejects `A`.
It rejects every negative, whose total weight is only `k-1`.

Every positive in `A` has guard one and oracle value forced to one. On a
negative, the guard is either zero or the negative lies in `B`, forcing the
oracle to zero. Therefore `D` is robust under every admissible monotone oracle
interpretation. Its single rectangle satisfies `A_1`.

### Size of the threshold computations

For an ordered list of `m` bits, the standard recurrence is

```text
H(i,j) = H(i-1,j) OR (x_i AND H(i-1,j-1)),
H(i,0)=1,  H(0,j)=0 for j>0.
```

Keep each state once in a shared DAG. Computing threshold `t` uses at most
`2*m*t` internal binary gates, plus input and constant sources. The base has
`s` threshold computations and two short joining trees, so `D` has
`O(N+sNk)` nodes. More explicitly the reference construction has at most

```text
N + 2s + 3 + 2sNk
```

nodes, with sources included. This is polynomial even when `k,s` grow with `N`.
The algorithm does not enumerate the hard-domain points to construct this DAG.

## 3. Exact locality and constant-fixing errors

Let

```text
M_A = binom(N-s,k-s),
M_B = binom(N-s,k-s-1),
alpha = M_A/binom(N,k),
beta  = M_B/binom(N,k-1).
```

Then

```text
beta = ((k-s)/k)*alpha,
mu = alpha*beta.
```

Fixing `y=0` leaves precisely `A` as false negatives, with total conditional
error `alpha`. Fixing `y=1` accepts all positives and makes precisely `B` false
positives, with total error `beta`. Since `s>0`, `beta<alpha`.

For the one rectangle, the minimum probability-weighted cover is therefore
exactly `beta`, and it equals the best actual constant-fixing error in this
example. This is consistent with the general bound `beta<=sqrt(mu)`.

## 4. The literal-cost cut is exponential

Every positive has `k` one bits, and every negative has `N-k+1` zero bits. A
vertex cover of the complete bipartite rectangle `A x B` must contain all of
`A` or all of `B`. Hence the gate-cost cut from the exact-cleanup theorem is

```text
tau_cost = min(k*M_A, (N-k+1)*M_B)
         = (k-s)*binom(N-s,k-s).
```

The identity follows from
`(N-k+1)*binom(N-s,k-s-1)=(k-s)*binom(N-s,k-s)`.
Since the hard sides are antichains, no forced closure changes this calculation.

For the concrete growing family

```text
N=4t, k=2t, s=t, t>=1,
```

the positive probability satisfies

```text
alpha = (2t)_t/(4t)_t <= 2^(-t),
beta = alpha/2,
mu <= 2^(-2t-1),
tau_cost = t*binom(3t,t) >= t*3^t.
```

The falling-factorial estimate holds factor by factor. The binomial estimate
uses `(3t-i)/(t-i)>=3` for `0<=i<t`. Thus locality is exponentially small while
this literal-based repair budget is exponential in the input width.

### Individual certificate rigidity still holds

If a monotone conjunction accepts a positive `u` and rejects every weight-
`k-1` negative, it must contain all `k` one coordinates of `u`. If it omits a
one coordinate `i`, the negative `u` with that bit removed satisfies the term.

Dually, a monotone clause rejecting `v` and accepting every weight-`k` positive
must contain all `N-k+1` zero coordinates of `v`. Omitting one zero coordinate
`i` makes the positive obtained by adding that bit falsify the clause.

Consequently a safe DNF covering `A` needs a distinct full term for each of its
positives, and a safe CNF rejecting `B` needs a distinct full clause for each
of its negatives. The exponential cut budget is not caused by failing to find
shorter individual safe terms or clauses. Internal sharing changes the model.

## 5. A shared repair is polynomial and exact

The oracle promise has the ordinary monotone implementation

```text
h(x) = T_{[N]\S,k-s}(x).
```

Every positive in `A` has exactly `k-s` outside ones, while every negative in
`B` has exactly `k-s-1`. Thus `h` is admissible and uses `O(Nk)` nodes.

Substituting it into the outer circuit gives

```text
C_shared(x) = C_base(x) OR (G_S(x) AND T_{[N]\S,k-s}(x)).
```

This computes threshold `k` on the **entire** cube. If the input has fewer
than `k` ones, neither term can accept. If it has at least `k` ones and misses
a coordinate in `S`, the corresponding leave-one-out threshold in the base
accepts. Otherwise it contains all of `S` and has at least `k-s` outside ones,
so the second term accepts.

Equivalently, after fixing `y=0`, add the safe positive corrector

```text
M(x) = G_S(x) AND T_{[N]\S,k-s}(x).
```

It accepts all of `A`, rejects every `V`, and has `O(Nk)` nodes with shared
threshold states. The full repaired circuit has `O(N+sNk)` nodes. For
`N=4t,k=2t,s=t`, this is `O(t^3)`, in contrast to the exponential
`tau_cost>=t*3^t` above. An entirely different direct threshold circuit even
has size `O(Nk)`.

This is an explicit separation between an optimal **unshared literal repair
certificate** and a shared monotone repair, not a lower bound against ordinary
circuits. It does not assert that the analogous CLIQUE cleanup promises have
these threshold implementations; their graph structure matters.

## 6. Verification

`tools/verify_shared_threshold_repair.py` builds the robust CLO, the shared
oracle implementation, the fixed circuit with its shared positive correction,
and a direct threshold DAG. On small domains it checks the robust oracle
contract, exact locality and cut cost, both constant-fixing errors, every
omitted-literal rigidity witness, and the ordinary outputs on the entire cube.

The larger examples construct actual polynomial-size DAGs at widths 16, 32,
and 64. They check the exact binomial formulas, node-count bounds, and selected
input evaluations. They do not enumerate those large hard domains or claim an
exhaustive truth-table check at those widths. The asymptotic statements follow
from the recurrences and algebra above.

The example explains why a lower bound on the literal-cost cut cannot alone
settle the shared-repair question in the main program. A successful CLIQUE
argument must use additional structure to bound arbitrary shared computations.
