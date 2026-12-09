# Matching-prefix reachability and the cost of rectangle gluing

> **Later depth-sensitive counterpart:** [KW_TRANSCRIPT_UNFOLDING.md](KW_TRANSCRIPT_UNFOLDING.md) unfolds the deterministic KW transcript tree (rather than shared reach neighborhoods), giving an exact-locality robust CLO of size <=2^(D+1)-1 and A_{2^B}. This supplies a source depth--defect tradeoff, but the size may be exponential in D; the zero-defect scan barrier still refutes generic polynomial compression.

## Scope

This note strengthens the exact reached-pair compiler and zero-defect scan
barrier. It gives an elementary exact rectangle-complexity calculation on
the original source CLIQUE hard sets, a contrasting approximation bound,
and a general sufficient routing contract for arbitrary rectangle covers.
All conclusions are restricted to the stated representations. No
unrestricted CLIQUE circuit lower bound or P-versus-NP separation is claimed.

## 1. A matching prefix in the universal scan

Use n vertices, k>=3, and q=k-1 colors. Positives are pure k-cliques K_B
with |B|=k; negatives are complete q-partite graphs induced by onto colorings
chi:[n]->[q]. Use the source uniform clique and uniform onto-coloring
product measure.

Let M={e_1,...,e_m} be a matching of m>=1 edges, with 2m+k<=n.
Put t=floor(k/2), and order the universal zero-defect scan of
[ZERO_KW_DEFECT_SCAN_BARRIER.md](ZERO_KW_DEFECT_SCAN_BARRIER.md) so that
the matching edges are scanned first, in that order. Let g be the
continuation immediately after this prefix. The base circuit may be any
NNF hard-set separator, including the polynomial-size density separator.
The scan preserves its whole-cube function.

For a positive and a negative define the matching patterns

    S(B) = {i : both endpoints of e_i belong to B},
    T(chi) = {i : the endpoints of e_i have different colors}.

At every scanned coordinate the path terminates exactly when the positive
has a 1 and the negative has a 0. Consequently the exact reach relation is

    E_g = {(K_B,G(chi)) : S(B) subseteq T(chi)}.                 (1)

The graph, rather than its particular coloring name, determines T.

## 2. All patterns occur

Every positive matching pattern has size at most t. Conversely, every
S subseteq [m] of size at most t occurs: choose both endpoints of every
edge in S, and fill the remaining k-2|S| vertices from the n-2m vertices
outside the matching. There are at least k such outside vertices, so no
unwanted matching edge is introduced.

Every T subseteq [m] occurs on a source negative. Give the first endpoint
of each matching edge color 1 and its second endpoint color 2 if the
edge index is in T, and color 1 otherwise. Assign all q different colors
to q distinct outside vertices and color any remaining vertices arbitrarily.
This realizes T in a surjective coloring. Distinct T yield different
negative graphs.

Write

    A = sum_{j=0}^{min(m,t)} binom(m,j).

The reach relation is thus precisely the incidence matrix of bounded-size
subsets S contained in arbitrary subsets T, with duplicate rows and
columns allowed in the full graph-indexed matrix.

## 3. Exact complexity theorem

The number of distinct nonempty row neighborhoods at g is exactly A.
Indeed, distinct S,S' can be distinguished by choosing T equal to one
of S,S' which fails to contain the other. Every row is nonempty by T=[m].

The number of distinct nonempty column neighborhoods at g is exactly 2^m:
the singleton S={i} tests membership of i in T. Every column is nonempty
by S=empty. The hypotheses m>=1 and k>=3 ensure these singleton patterns
are available.

**Theorem.** The minimum number of rectangles whose union is exactly E_g
is A. Its real matrix rank and nonnegative rank are also exactly A.

**Proof.** The A row-neighborhood classes provide an exact rectangle cover,
and a sum of A rank-one nonnegative matrices represents its indicator.
For the reverse rectangle bound, choose a canonical positive u_S and
a canonical negative v_S for every bounded-size pattern S. Each
(u_S,v_S) is in E_g. For distinct S,S', at least one crossed pair
(u_S,v_S'), (u_S',v_S) is not in E_g: simultaneous inclusion both ways
would imply equality. Any rectangle contained in E_g therefore contains
at most one of these A diagonal pairs. All A must be covered.

For the real rank, restrict to the A canonical positives and A canonical
negatives indexed by the same bounded-size patterns, ordered by increasing
cardinality, with ties ordered arbitrarily. The submatrix has entries
1[S subseteq T]. It is upper triangular with diagonal ones, hence has
rank A. The row-class representation gives the matching upper bound.
Nonnegative rank lies between the real rank and the explicit A-term
nonnegative factorization. QED.

The maxima W_row and W_col from the preceding compiler are therefore
at least A and 2^m, respectively, even though the entire scan has zero
reached-path defect. In the growing source regime 5<=k<=n^(1/4), choose
m=floor((n-k)/2). Then m=Theta(n), t=Theta(k), and for sufficiently large
n, m>=t. Using binom(m,t)>= (m/t)^t gives A>=n^(Omega(k));
the column count is 2^Theta(n). This is a direct combinatorial result,
not an inference from the source monotone lower bound. It does not say
that every scan order or every representation has these parameters.

## 4. Exact complexity versus approximation mass

The single rectangle U x V is a superset of E_g. Its excess mass equals
the probability that the scan finds a monotone witness among the matching
prefix. For a fixed matching edge e,

    Pr[e present in K_B] = k(k-1)/(n(n-1)).

Under the uniform onto-coloring measure, the probability that its
endpoints receive the same color is at most 1/q. To see this, let F(a,q)
be the number of onto maps from a labeled a-element set to [q].
Contracting the two endpoints gives exactly F(n-1,q) colorings with
equal endpoint colors. Every onto map on the contracted domain has q
extensions to the original domain (retain the color of one endpoint
and independently choose the color of the other). Thus
F(n,q)>=q F(n-1,q), giving the bound. Independence of the positive and
negative samples and the union bound yield

    Pr[(u,v) notin E_g]
       <= m * k(k-1)/(n(n-1)) * F(n-1,q)/F(n,q)
       <= m*k/(n(n-1)).                                       (2)

This is O(k/n) for m<=n/2 and tends to zero in the stated source regime.
The nonconstant-coloring model also has equal-color probability at
most 1/q by the explicit counting formula in
[WITNESS_TEMPLATE_LOCALITY_CALCULUS.md](WITNESS_TEMPLATE_LOCALITY_CALCULUS.md).

Thus an intermediate relation with n^(Omega(k)) exact rectangle
complexity can be approximated by one rectangle with very small
excess mass. This does not establish a low-locality CLO: an approximate
intermediate relation must remain consistent with every later local
transition, and error at negative leaves is the relevant oracle union.

## 5. General rectangle-gluing lemma

Let P,Q be nonempty finite hard sides and suppose r rectangles
A_j x B_j cover P x Q (their sides may be larger than P,Q).
Assume supplied monotone signals H_j(x) are certified 1 on A_j and
0 on B_j for every admissible interpretation of the underlying oracles.
There need be no relationship between values away from the promised sets.

Define membership vectors

    a(u)_j = 1[u in A_j],
    b(v)_j = 1[v notin B_j].

For each u in P and v in Q, coverage supplies j with a(u)_j=1,
b(v)_j=0. Therefore the two incidence-vector families are monotonically
separable. Any monotone circuit G separating all a(u) from all b(v)
is a valid glue: substitute H_j for its j-th input. On a positive u the
signal vector is at least a(u), and on a negative v it is at most b(v).
Monotonicity proves correctness for every allowed interpretation.

Conversely, in the pointwise contract model where only the promised
ones and zeros of each signal are known, a glue required to work for
all such allowed pointwise values must accept a(u) and reject b(v).
Hence the optimum monotone glue gate count, with the r signals as
available sources, is exactly the optimum monotone separation gate count
of these incidence families. This is a claim about that local contract,
not a necessity for every construction exploiting correlations between
the actual child signals. On separate antichains with independent
monotone oracle interpretations, the two extremal profiles are also
realized by admissible total functions.

A constructive upper bound is the DNF

    G(z) = OR_{u in P} AND_{j:u in A_j} z_j.

It need only include distinct supports. More generally for every u
choose a nonempty subset K(u) of its membership support such that

    for every v in Q there exists j in K(u) with v in B_j.

Using only the K(u) terms still works. If all chosen supports have size
at most d, 1<=d<=r, the number of distinct terms is at most
M_d=sum_{i=1}^d binom(r,i). With binary gates, these terms and their OR
use at most d*M_d-1 gates, with the H_j already supplied. This allows
constant d even when the full membership load is large. The choice
of minimum support can require combinatorial search; no efficient
algorithm on succinct hard domains is claimed. There is a dual CNF
statement using negative supports.

### Gluing is not free, even on the source domain

Take the full source hard pair and one rectangle for each graph edge e:

    A_e = {u:u_e=1}, B_e = {v:v_e=0}.

They cover U x V by monotone separability (a k-clique cannot be contained
in a (k-1)-partite graph). There are only N=binom(n,2) rectangles, and
each H_e can be the ordinary input x_e. The incidence vectors are
exactly the original graph inputs u and v. Therefore any monotone glue
on those H_e separating U,V is itself an ordinary monotone separator
on the source domain. The source distributional lower bound in
[SOURCE_DISTRIBUTIONAL_MONOTONE_BOUND.md](SOURCE_DISTRIBUTIONAL_MONOTONE_BOUND.md)
gives a superpolynomial lower bound in its growing-k regime. The
argument applies even with arbitrary DAG sharing. A polynomial
rectangle cover does not imply polynomial-size monotone glue.

This is a barrier to the local gluing strategy, not an impossibility
claim for all possible compilers exploiting other structure.

## 6. A routed-rectangle compiler

For each gate g of a supplied binary NNF DAG choose a finite family
of nonempty rectangles R_g, each contained in its feasible 1/0 product
{u:g(u)=1} x {v:g(v)=0}. Require the root family to include U x V.
Fix the local first-eligible descent rule. For a state P x Q at an OR
gate split P by Alice's branch choice; for an AND split Q by Bob's
choice. In either case require every nonempty routed product
(P_b x Q or P x Q_b) to be contained in the union of the corresponding
child's rectangle family. Call this the routing-closure contract.

Process gates from leaves to root. Each state at a positive literal
uses that input, each state at a negative literal introduces a fresh
oracle with that promise rectangle. No feasible state exists at a
constant. At an internal state, apply the gluing lemma to each
nonempty routed product and its child's supplied state outputs.
Then OR the branch outputs at OR, AND them at AND. These operations
preserve the state contract; induction at the root gives a robust CLO.
All state outputs are shared across parents and the construction is
acyclic.

Let S=sum_g |R_g|, and let L be the sum of all branch-glue internal
gate counts with child outputs treated as available inputs.
At most S additional nodes are needed (one leaf source or one final
binary gate per state). Thus

    size <= S+L,
    R_oracle = sum_{negative literal g}|R_g|.

The resulting oracle union is exactly the union of the selected
negative-literal rectangles if unused sources are retained. The locality
of that union is the parameter to bound; pruning unused sources cannot
increase it. If every family is an exact cover of the actual reach
relation E_g, the routing-closure condition is automatic and the
oracle union before pruning is exactly Rev. More generally one may use
feasible supersets, provided routing closure holds. Every reached
pair remains covered throughout the chosen path, but there may be
additional negative-leaf pairs. Equation (2) at one intermediate gate
is not a bound on those extra leaf pairs.

This generalizes the row/column construction to arbitrary covers at an
explicit glue cost. A cheap cover is insufficient without cheap glue,
and approximate covers need a routing-closed choice with controlled
negative-leaf union. Even polynomial values of S and L would not
automatically give the useful locality and positive-overlap parameters
needed in the source lower bounds.

## 7. Executable checks

Run:

    python tools/verify_matching_prefix_reach.py

The standalone local run passed compilation and checked 56 canonical
matching-prefix domains (93,692 hard pairs), five explicit source mass
cases (419,770 positive/coloring pairs), 937 covering incidence systems
(8,620 admissible pointwise evaluations), and 1,276 actual routed DAG
constructions. The latter include exact row, column and singleton-pair
covers and feasible-product supersets; 236 of the feasible variants
strictly enlarge the reversed-pair union. Robustness is checked using
the extremal monotone oracle interpretations. Finite tests do not
establish the asymptotic statements; those follow from the displayed
arguments. No independent external review is claimed.

The surviving research target is a structural bound on the joint
routing-closed cover, glue cost, and negative-leaf locality for a
representation derived from unrestricted full CLIQUE circuits. The
generic reached-path-defect bridge remains refuted.
