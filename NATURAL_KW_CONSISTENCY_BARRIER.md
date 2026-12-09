# Natural KW consistency: large feasible-leaf error versus costly path membership

## Result, definitions, and limits

This research note isolates two distinct obstructions in attempts to convert
a deterministic negation-normal-form (NNF) circuit descent into a low-error
monotone Karchmer--Wigderson (KW) protocol. Its claims apply to specific
consistency predicates, not to every possible proof method.

The source hard sets are:
- U: pure k-clique graphs on n labeled vertices, uniformly distributed;
- V: complete graphs with exactly q=k-1 nonempty color classes, uniformly
  distributed (equivalently, induced by a uniform onto q-coloring).

For a fixed NNF AND/OR DAG separating U from V, the natural consistency
set at a pair (u,v) is the set of nodes g with g(u)=1 and g(v)=0. A
negative literal NOT x_e in this set is a bad feasible leaf: e is not a
monotone KW witness. This error differs from the error of a *single*
deterministically selected descent path.

The main findings are:

(1) If n>=2k>=6, even one negative graph-edge literal gives the natural
feasible-leaf error strictly above 3/8 under the source product measure.
Consequently the natural error is zero (when there are no negative leaves)
or exceeds 3/8 (when there is at least one).

(2) Exact membership in the reached path of a matching-first universal scan
requires at least ceil(log_2 A) deterministic communication bits at one
continuation node, where A=sum_{j=0}^{min(m,floor(k/2))} binom(m,j).
With m=floor((n-k)/2) this is Omega(k log n) in the growing source regime.

These are scoped barrier theorems and are not a proof that P differs from NP.
The protocol/CLO connection is due to Jan Krajicek,
[Randomized feasible interpolation and monotone circuits with a local oracle](https://arxiv.org/abs/1611.08680);
compare the local [hybrid protocol contract](HYBRID_CLO_PROTOCOL_CONTRACT.md).

## 1. Exact reverse-edge mass

Fix a graph edge e={a,b}, let 3<=k<n and q=k-1.
The positive probability that the edge is absent is exactly

    Pr_U[u_e=0] = 1 - k(k-1)/(n(n-1)).

Let F(n,q) be the number of onto functions from n labeled vertices to
q labeled colors:

    F(n,q) = sum_{j=0}^q (-1)^j binom(q,j)(q-j)^n.

Identifying endpoints a,b gives a bijection between onto n-colorings
in which a,b have equal color and onto colorings of n-1 vertices.
Therefore

    Pr_V[v_e=1] = 1 - F(n-1,q)/F(n,q).

The source distributions on U and V are independent; hence the exact
reverse-literal mass is

    p_rev(n,k)
      = (1-k(k-1)/(n(n-1)))
        (1-F(n-1,k-1)/F(n,k-1)).                       (1)

Every onto (n-1)-coloring can be extended by adding the deleted endpoint
in any of q colors, giving q distinct onto n-colorings. Thus
F(n,q)>=q F(n-1,q) and Pr_V[v_e=1]>=1-1/q.

If n>=2k, then

    k(k-1)/(n(n-1)) <= (k-1)/(2(2k-1)) < 1/4,

and q>=2. Substituting in (1) proves

    p_rev(n,k) > (3/4)(1/2) = 3/8.                   (2)

For the different negative measure induced by nonconstant q-colorings,
the exact equal-color probability is

    (q^(n-1)-q)/(q^n-q) < 1/q,

so the same strict >3/8 bound holds with that measure too.

## 2. The natural feasible-leaf gap

Let C be an NNF graph-edge circuit separating U from V, with unreachable
nodes pruned. Put

    F_nat(u,v) = {g : g(u)=1 and g(v)=0}.

At a named gate g, Alice locally evaluates g(u) and Bob locally evaluates
g(v). Two communicated bits determine membership, without exploring the
path. At an OR gate Alice can choose a child which is 1 on u; at an
AND gate Bob can choose a child which is 0 on v. These local moves
maintain membership in F_nat.

Define the natural feasible-leaf error epsilon_nat as the source product
probability that F_nat contains at least one *negative literal leaf*.
For any negative edge literal NOT x_e, it is in F_nat precisely on the
rectangle {u:u_e=0} x {v:v_e=1}. This rectangle has mass p_rev(n,k)
by (1). Therefore:

**Natural consistency theorem.** For n>=2k>=6, if C contains at least
one negative graph-edge literal, then epsilon_nat>3/8. If it contains
none, epsilon_nat=0 and C is syntactically monotone. This is a sharp
qualitative gap for this specific consistency predicate; error is not
bounded by the reached-path defect or by the number of negative gates.

**Source lower-bound corollary.** In the explicit range of
[SOURCE_DISTRIBUTIONAL_MONOTONE_BOUND.md](SOURCE_DISTRIBUTIONAL_MONOTONE_BOUND.md),
n>=2^256, 5<=k<=n^(1/4), and
L0=n^(floor(sqrt(k))/16), any source-separating NNF circuit of size
s<=L0 must contain a negative literal. Otherwise the circuit would
be an ordinary monotone exact separator contradicting the established
source distributional lower bound. Consequently epsilon_nat>3/8 for
every such small circuit. This conclusion does not apply to arbitrary
consistency predicates or to auxiliary variables prior to projection.

### A zero-path-defect but high-feasible-error wrapper

Let D be any ordinary monotone exact separator of the hard sets, and
form the whole-function-equivalent circuit

    C = D OR (D AND NOT x_e),

with the original D as the first child of the root OR. Deterministic
first-eligible descent enters the original D for every positive-negative
hard pair, so reached-path orientation defect is zero. The natural
consistency set nevertheless contains the negative leaf NOT x_e on
every pair with u_e=0,v_e=1. For the finite n=4,k=3 onto-coloring
source pair, that rectangle has mass exactly 2/7. The checker builds
an actual triangle DNF for D and verifies the discrepancy on all
28 hard pairs, not just by a probability calculation.

## 3. Exact path membership requires communication

Consider the matching-first scan of
[MATCHING_PREFIX_REACHABILITY_AND_GLUE.md](MATCHING_PREFIX_REACHABILITY_AND_GLUE.md).
Fix m disjoint graph edges, where 2m+k<=n, and t=floor(k/2).
For a positive pure clique let S be the subset of scanned edges
wholly inside the clique; for a negative multipartite graph let T
be the subset of scanned edges present in the negative graph.

The continuation gate g is reached exactly for

    E_g(u,v)=1 iff S subseteq T.

Every positive S subseteq [m] of size <=t is realizable, and every
negative T subseteq [m] is realizable by an onto coloring. Write

    A = sum_{j=0}^{min(m,t)} binom(m,j).

For every such S choose canonical inputs u_S and v_S with matching
pattern S. Each (u_S,v_S) is a positive instance of membership in E_g.
For distinct S,S', at least one cross pair (u_S,v_S') or (u_S',v_S)
is negative: both subset relations could hold only if S=S'.
Thus these A diagonal pairs form a 1-fooling set.

A deterministic two-party protocol communicating c bits has at most
2^c accepting transcript leaves; each leaf defines a combinatorial
1-rectangle. A rectangle cannot contain two of the diagonal pairs.
Therefore

    CC_det(E_g) >= ceil(log_2 A).                    (3)

This also lower-bounds the logarithm of the minimum number of 1-rectangles
in a nondeterministic accepting cover. It does NOT assert the same bound
for bounded-error randomized communication.

With m=floor((n-k)/2) and 5<=k<=n^(1/4),
A>=binom(m,t)>=(m/t)^t. Consequently

    CC_det(E_g) >= t log_2(m/t) = Omega(k log n)

in the growing source regime. The original shared scan DAG still has
only O(binomial(n,2)) additional gates. The hard object is membership
in this *specific* path-consistency relation.

## 4. What the remaining proof route must do

The cheap natural predicate F_nat has at most two-bit membership
communication but has feasible-leaf error >3/8 whenever a negative
literal exists. The exact path predicate avoids artificial feasible bad
leaves but can require Omega(k log n) deterministic communication at a
single continuation node of a small DAG. Neither can be substituted
uncritically for the other in the published protocol-to-CLO lemma.

A third consistency predicate could still work. It would need a
simultaneously justified small membership communication cost, controlled
feasible-leaf error, polynomial compilation overhead, and source oracle
locality/overlap bounds. No such unrestricted source-specific theorem
is established in this repository. The results above do not address
arbitrary full-function CLIQUE circuit lower bounds directly.

## 5. Reference verification

Run the standard-library script tools/verify_kw_consistency_tradeoff.py.
It checks exact onto and nonconstant coloring counts, all edge choices
and selected natural unions for six small CLIQUE domains, and the
n=4,k=3 redundant-negation wrapper. It also enumerates 32 canonical
matching inclusion matrices, checks their fooling sets, and constructs
positive/negative pattern realizations.

Local checks: 77,735 positive-negative source graph pairs,
114,676 canonical relation entries, 806 fooling-set diagonal instances,
and 28 pairs for the explicit wrapper. The finite tests establish
regression coverage; the written counting proofs establish the general
statements. No claim of independent external mathematical review is made.
