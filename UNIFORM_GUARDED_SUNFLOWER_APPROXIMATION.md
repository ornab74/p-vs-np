# Uniform guarded sunflower approximation and adaptive-fixing barriers

## Status and scope

This note returns to the circuit computation, rather than just the
distribution of accepting and rejecting labels. It derives a simultaneous
approximation theorem for the graph/oracle interface of a supplied
robust monotone CLO, with an explicit new parameter: the number of
distinct monotone oracle guards generated at each approximation gate.

The underlying ordinary sunflower argument is classical. The
directional estimates in Krajicek--Oliveira, arXiv:1704.06241v3,
Section 4, Lemmas 5--6
(https://arxiv.org/html/1704.06241v3#S4) approximate each
constant-fixed circuit separately. Our finite ordinary version is
[SOURCE_DISTRIBUTIONAL_MONOTONE_BOUND.md](SOURCE_DISTRIBUTIONAL_MONOTONE_BOUND.md).
Here we account for graph-only error events uniformly across all
oracle assignments, provided the guarded approximation has sufficiently
few distinct coefficient functions at each gate. No priority claim
about this elementary conditional extension is made.

We also give two obstructions: a small circuit with many different
guards even on the actual pure-clique inputs, and an explicit adaptive
assignment for which individually tiny fixed-assignment errors become
almost certain. Neither is an unrestricted circuit lower bound.
P versus NP and the unrestricted-to-useful-CLO conversion remain open.

## 1. Setting

Let n>k>=3, q=k-1, N=binom(n,2). The positive distribution P is
uniform on the pure k-cliques U. The negative distribution Q is
uniform on the complete exactly-q-partite graphs V, equivalently
uniform onto q-colorings. Let rho be the probability of an onto
coloring before conditioning. Write D(x,y) for a binary monotone
AND/OR DAG of source-inclusive size s, with N ordinary graph
coordinates, R oracle coordinates, and optional constants.

For a vertex set S, let c_S(x) be the ordinary monotone indicator
that every graph edge inside S is present, with c_empty=1.
Singleton indicators also equal one and are normalized to the
empty indicator.

Fix integers 2<=ell<=k-1, p>=2, and define the ordinary source
parameters

    M=(p-1)^ell*ell!,
    a=binom(n-ell-1,k-ell-1)/binom(n,k),
    r=binom(ell,2)/q,
    eta=Q[a fixed ell-vertex set is rainbow].

A labelled term (S,h) denotes c_S(x) AND h(y), where |S|<=ell
and h is a monotone Boolean function of the oracle variables.
A family denotes the OR of its terms. Zero guard functions can
be deleted. All choices below are fixed before sampling the
graph or selecting an oracle assignment.

## 2. Shared guarded approximation

Process the original DAG in topological order.

- At an ordinary edge source x_ab use ({a,b},1). At an oracle
  source y_j use (empty,y_j). Constant zero gives no terms and
  constant one gives (empty,1).
- At OR take the union of child terms.
- At AND take every pair of child terms (S,h),(T,g), forming
  (S union T, h AND g). Discard terms whose vertex union is
  larger than ell. A zero guard can be discarded for free.

The clique completion at AND is exact on pure positive
cliques: every nonconstant accepted indicator has its vertices
inside the positive clique. For arbitrary graph inputs,
completion only decreases the AND of the child indicators.

Before pruning, we may factor equal vertex supports by OR-ing
their guards. In the canonical finite implementation we always
do this at every gate:

    (c_S AND h) OR (c_S AND g) = c_S AND (h OR g).

This is an exact identity, also when h and g are complex
monotone functions. We then group terms by their guard function.
Within a group, all terms have exactly the same guard.
Normalize absorbed indicators and apply the ordinary
p-sunflower replacement until at most M distinct indicators
remain in that group: replace a sunflower's p terms by the
core indicator with the SAME guard. This is possible by the
usual sunflower bound for sets of size at most ell.

Semantic equality of guard functions may be used when grouping;
it need not be efficiently decidable. One may instead group
identical named expressions, using fewer equalities. The proof
is a finite construction and a lower-bound criterion, not a
claim of an efficient general compression algorithm.

Let W>=1 be the maximum number of nonzero guard groups at any
gate after the optional factoring and before sunflower pruning,
taking one if all groups are empty. A fixed choice of factoring
and sunflower replacement schedule defines W. Each processed
gate contains at most W*M terms. Guard functions stay monotone
because the only operations on them are AND and OR.
The width counts coefficient functions, NOT the number of
original oracles, the support cardinalities, or the number
of positive input profiles.

**Theorem 1 (simultaneous directional approximation).**
There exist graph-only exceptional sets P_bad subset U and
Q_bad subset V such that

    P(P_bad) <= A_W = s*(W*M)^2*a,
    Q(Q_bad) <= B_W = s*(W*M)^2*r^p/rho,

and for the approximating output F(x,y),

    u outside P_bad: for EVERY y, D(u,y)<=F(u,y),
    v outside Q_bad: for EVERY y, F(v,y)<=D(v,y).

The same exceptional sets can be used at every original gate.
In particular the quantifier over y is simultaneous, including
assignments chosen as arbitrary functions of x.

**Proof.** Each AND starts with at most (W*M)^2 term pairs;
each OR has at most 2*W*M <= (W*M)^2 candidates. The last
inequality uses M>=2. Factoring or subsuming terms does not
increase the number of terms. Replacing a p-sunflower by its
core strictly decreases the term count within its group, so
there are at most (W*M)^2 replacements at a gate in total.

For a positive loss, record the graph event that a particular
discarded vertex union is present in the pure k-clique.
Its probability is at most a, since the discarded set has
at least ell+1 vertices (and if it has more than k the
probability is zero). Outside the union of these events,
every AND of two accepting approximate child terms still
has its completed term, and all pruning replacements only
increase acceptance. The original and approximate values
therefore satisfy the claimed positive inequality by gate
induction, for every possible oracle assignment.

For negative gain, a replacement with common guard h can
increase acceptance only if h(y)=1, the core is rainbow, and
ALL p of the replaced indicators fail. Omitting h(y)=1 gives
a graph-only event. Before onto conditioning, fix the actual
injective coloring of the core. The disjoint petals have
independent colors, and the probability of each extension
failing to be rainbow is at most r by the collision union
bound. If the core has a collision, the event does not occur.
Averaging over the core gives probability at most r^p,
including the cases of an empty or singleton core. Thus the
union of these events has unconditional probability at most
s*(W*M)^2*r^p. Divide by rho for the onto distribution.
Outside this union, every local replacement introduces no
negative gain for ANY y. Clique completion and truncation
only decrease acceptance. Gate induction yields the claimed
negative inequality. QED.

Notice that there is no factor 2^R in these bounds. The
common-guard requirement is what makes the graph event for a
replacement sufficient simultaneously for all oracle assignments.
Arbitrary active-guard sunflower pruning would not justify
this argument (see Section 5).

## 3. Consequence for robust CLOs

Now assume D is a robust CLO with promise rectangles U_j x V_j,
and let E be their union, of locality mu. The two source hard
sides are separately antichains. The least-positive and
greatest-negative oracle vectors are

    lo_j(u)=1[u in U_j],
    hi_j(v)=1[v notin V_j].

For a pair outside E, lo(u)<=hi(v) coordinatewise.
Robustness gives D(u,lo(u))=1 and D(v,hi(v))=0.

For every u outside P_bad, choose one term (S,h) of F with
c_S(u)=h(lo(u))=1. If v is outside Q_bad and the pair is
outside E, monotonicity of h gives h(hi(v))=1. Hence if
c_S(v)=1 also, F(v,hi(v))=1, contradicting the simultaneous
negative guarantee and robustness. It follows, for every
such u, that

    {v:c_S(v)=1} subseteq E(u) union Q_bad,

where E(u)={v:(u,v) in E}. Since |S|<=ell, the probability
that its indicator accepts is at least eta (extend S to an
ell-set; rainbow on the extension suffices).

Integrate Q(E(u))>=eta-B_W over all good u. The exact finite
consequence is

    BOXED: mu >= max(0,1-A_W)*max(0,eta-B_W).          (1)

This requires neither A_d nor a negative-overlap bound.

**Explicit source width lower bound.** In the source range

    n>=2^256, 5<=k<=n^(1/4), ell=floor(sqrt(k)),
    p=ceil(10*sqrt(k)*log_2(n)), L0=n^(ell/16),

suppose s*W^2<=L0. The previously proved parameter estimates
apply with effective size s*W^2 in place of s: M<=n^(5ell/16),
A_W<=n^(-ell/16-3/4)<=1/2, eta>=1/3 and B_W<=1/12.
Equation (1) then implies mu>=1/8. Thus for locality <=1/16,

    BOXED: s*W^2 > L0,
           W > sqrt(L0/s).                             (2)

For fixed polynomial size s<=n^a and growing k this forces
W>n^(ell/32-a/2), a superpolynomial guard width, for the
specified approximation scheme. This is a necessary condition
on any supplied small robust source CLO, not a proof that
its guard width is always small.

The condition is not simply bounded accepting support. For
example G(x) AND H(y) with graph-only G and oracle-only H
has W=1 under the exact same-support factoring at each
oracle-only gate. The function
H(y)=AND_{j=1}^m (y_{2j-1} OR y_{2j}) has 2^m distinct minimal
accepting supports, all represented by one coefficient guard.
This example concerns the approximation scheme, not a small
low-locality separator of the source pair.

## 4. Explicit high guard width and exact separated-term rank

Let m,r0>=1 with r0>=2, 2*m<=ell and 2*m*r0+k<=n. Choose
m*r0 mutually vertex-disjoint edges e_ij, partitioned into
m groups of r0 edges. Consider the monotone graph/oracle function

    H(x,y)=AND_{i=1}^m OR_{j=1}^{r0} (x_(e_ij) AND y_ij).

This is an AND/OR DAG with 4*m*r0-1 nodes counting its ordinary
and oracle sources. It is not asserted to be a robust source
separator. At each group OR, the vertex supports and singleton
guards are distinct. At successive ANDs choose one edge from
each group. Since all chosen edges are disjoint, no union has
more than 2*m vertices, and no term is discarded. Different
choices give different vertex supports and different conjunctions
of oracle variables. Each guard group has a single member,
so there is no sunflower pruning. The canonical guarded
scheme therefore produces exactly r0^m terms at the root and

    W = r0^m.

For ell=floor(sqrt(k)), m=floor(ell/2) and
r0=floor((n-k)/(2*m)), this is n^Omega(sqrt(k)) in the growing
source range although H has O(n) nodes.

The exact graph/oracle separated representation cost is
also intrinsically large for this example. For each tuple
J in [r0]^m choose a pure k-clique u_J containing the endpoints
of the one matching edge e_(i,J_i) from each group, plus
k-2*m vertices outside the entire matching. Let y_J have
exactly one oracle bit equal to one per group, at J_i.
Then

    H(u_J,y_L)=1 iff J=L.

All these u_J are legitimate pure k-cliques. The matrix on
these row/column choices is the identity of order r0^m.
Any exact OR of separated terms g_h(x) AND f_h(y) on this
domain is a union of 1-rectangles. A 1-rectangle cannot contain
two diagonal entries, since that would include a crossed zero.
Consequently at least r0^m terms are required, even allowing
arbitrary graph-only and oracle-only factor functions.

This rules out a universal polynomial bound on the exact
separated-term count from small mixed DAG size. It does not
rule out every approximate representation, or a special
compiler exploiting a robust low-locality source separator.

## 5. Fixed-assignment error does not imply uniform error

The following finite source example isolates the quantifier
problem without requiring a large guard width theorem.

Let m=floor(n/2), with matching edges e_1,...,e_m, and form

    C(x,y)=OR_{i=1}^m (x_(e_i) AND y_i).

Use an ordinary per-constant-fixing sunflower approximator
with ell=2, p>=2 and M=2*(p-1)^2. For a fixed oracle vector y
let I={i:y_i=1}. All active terms are distinct disjoint
edges. If |I|<=M no pruning is required, and the approximator
is exact. If |I|>M, the ordinary OR pruning must at some gate
replace p disjoint edge indicators by the empty core; from
then on the root approximator is identically one. The
same conclusion holds if the single OR is folded in any
binary tree: a first replacement creates a constant-one
indicator which propagates to the root. Thus the negative
gain probability at this fixed assignment is exactly

    0                                  if |I|<=M,
    Onto(n-|I|,q)/Onto(n,q)             if |I|>M.

The latter ratio follows by contracting each disjoint
monochromatic edge. Equivalently the unconditioned event
has probability q^(-|I|), so after onto conditioning the
probability is at most q^(-|I|)/rho <= q^(-(M+1))/rho.
Each fixed assignment therefore has a very small error bound.

But choose the assignment *from the negative input v*:

    y_i(v)=1[v_(e_i)=0].

The exact circuit C(v,y(v))=0 for every v. The per-fixing
approximator is one whenever the number X of monochromatic
matching edges exceeds M. In unconditioned coloring
X is binomial with mean lambda=m/q and variance <=lambda,
because the matching edges are vertex-disjoint. If M<=lambda/2,
Chebyshev and onto conditioning give

    Q[X<=M] <= 4/(rho*lambda).

For 5<=k<=n^(1/4), q=k-1, lambda=Omega(n^(3/4)).
Choose p=ceil(n^xi) for any fixed 0<xi<3/8. Then
M=O(n^(2xi))=o(lambda), rho>=3/4 eventually, and

    BOXED: Q[adaptive negative gain] >= 1-4/(rho*lambda)
                                      =1-o(1).

Thus the supremum of fixed-assignment negative gain
probabilities tends to zero, but the probability of the
union of those error events (and of this explicit adaptive
choice's error) tends to one. A small per-fixing estimate
does not justify the same bound when the fixing depends on v.
The labelled construction in Section 2 instead leaves the
different guards separate, so no such same-guard replacement
occurs here.

This phenomenon can occur at a reachable gate in an actual
robust source CLO without an increase in locality. Given any
robust base D_0, append C as a new OR branch with fresh oracle
promises

    U'_i=empty, V'_i={v in V:v_(e_i)=1}.

On negatives each term of C is zero under every admissible
interpretation. On positives D_0 already accepts. Therefore
D_0 OR C is robust and all new rectangles are empty, so its
locality is unchanged. The greatest-negative vector of the
fresh oracles is exactly the adaptive assignment above. The
root OR approximator inherits the erroneous constant-one
branch under the fixed-assignment procedure. If nonempty
positive sides are required, choose one positive pure clique
for each new U'_i. This changes locality by at most m/|U|,
which tends to zero in the growing source range, and the
same negative argument still works.

This padding construction may be removable by another
normalization, and no polynomial size of D_0 is assumed.
It refutes only the automatic uniform-error inference for
these ordinary per-fixing approximators, not a more refined
compiler or the original source lower bound.

## 6. Verification

Run:

    python tools/verify_uniform_guard_approximation.py

The standalone checker evaluates guard functions as exact
finite truth tables, implements the same-support OR factor
and common-guard sunflower construction, records graph-only
discard and replacement events, and evaluates every gate on
all oracle assignments of each small hard input. It also
constructs actual robust source guard CLOs and verifies the
pointwise locality argument of Section 3.

The local run passed:
- 144 mixed ordinary/oracle DAGs, 778 discarded sets and 147
  sunflower replacements; 7,626,240 gate/vector evaluations;
- 40 actual robust source CLOs, 101,464 source hard pairs
  and 4,071,776 gate/vector evaluations;
- a pure-oracle factoring fixture with 16 minimal supports
  and W=1;
- 6 adaptive matching domains, 168 fixed assignments,
  67,208 onto colorings and 14,632 adaptive gain instances;
- 9 exact product-width circuits, 137 root labels in total,
  and 5,271 diagonal-relation entries, using pure-clique
  graphs for the matrix rows.

The finite counts test the constructions and inequalities,
not the asymptotic size bound or the existence of a small
unrestricted circuit. No independent external mathematical
review is claimed.

## 7. Remaining obligation

Equations (1)-(2) expose the width cost of a simultaneous
guarded approximation. They strengthen the previously
proved profile and frontier constraints but do not show that
a polynomial-size robust CLO has polynomial guard width.
The explicit mixed product example shows that DAG size alone
cannot guarantee this for arbitrary monotone graph/oracle
computations. Likewise, an unrestricted full-CLIQUE circuit
has not been converted into a robust CLO with the required
locality or a controlled uniform approximation.

A graph-sensitive structural restriction that limits
relevant guard diversity, or another method that avoids
enumerating separated guards, is still necessary.
