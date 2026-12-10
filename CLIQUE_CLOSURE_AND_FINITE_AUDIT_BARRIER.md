# Clique/coloring closure and full-function finite-audit barrier

## Scope and provenance

The classical Tardos construction already supplies an efficient monotone
clique/chromatic-number sandwich function. This note applies it to the
*entire* monotone closures of the source hard sets. Additional constructions
give two monotone separators disagreeing on explicit gap graphs, nonuniform
vertex-invariant variants, an exponential family of maximal clique-free
high-chromatic graphs, and a polynomial-overhead patch matching arbitrary
finite transcripts of full CLIQUE while deliberately disagreeing elsewhere.
No priority claim for the classical results or the additional elementary
arguments is made. P versus NP and NP not in P/poly remain unproved.

References:
- E. Tardos, *The gap between monotone and non-monotone circuit complexity
  is exponential*, Combinatorica, 1987, pp. 141--142 (the edge-count
  perturbation is on p.142):
  https://www.cs.cornell.edu/~eva/Gap.Between.Monotone.NonMonotone.Circuit.Complexity.is.Exponential.pdf
- S. Jukna, explanation of Tardos's compensation for approximation error:
  https://web.vu.lt/mif/s.jukna/boolean/tardos.html
- The classical polynomial-bit-precision theta approximation theorem of
  Groetschel--Lovasz--Schrijver, discussed in:
  https://pmc.ncbi.nlm.nih.gov/articles/PMC9858314/
- Krajicek--Oliveira, revised arXiv:1704.06241v3, Section 5:
  https://arxiv.org/html/1704.06241v3#S5

Compare [OFF_PROMISE_REDUCTION_BARRIER.md](OFF_PROMISE_REDUCTION_BARRIER.md),
[COMPRESSION_BARRIER.md](COMPRESSION_BARRIER.md), and
[BLACK_BOX_AUDIT_SYNTAX_IMPOSSIBILITY.md](BLACK_BOX_AUDIT_SYNTAX_IMPOSSIBILITY.md).
The new audit theorem concerns finite semantic correctness, not the syntax
of a particular implementation.

## 1. Exact source closures

Fix n>=k>=3 and N=binom(n,2). The graph order is edge inclusion. Let
U be all pure k-cliques and V all complete exactly-(k-1)-partite graphs.
Write omega(G) for clique number and chi(G) for chromatic number.

    U_up   = {G: exists u in U with u subseteq G}
           = {G: omega(G)>=k},

    V_down = {G: exists v in V with G subseteq v}
           = {G: chi(G)<=k-1}.

The first identity follows from the definition of a clique. A subgraph
of a complete (k-1)-partite graph is (k-1)-colorable. Conversely a
proper coloring with at most k-1 nonempty classes can be refined to
exactly k-1 nonempty classes since n>=k-1; complete all edges between
classes. This proves the second identity.

The closures are disjoint. Their complement is

    Gap(n,k) = {G: omega(G)<k and chi(G)>=k}.

Every total monotone Boolean separator of U,V necessarily separates
their whole closures. Full CLIQUE has value zero throughout Gap(n,k).

## 2. Classical uniform polynomial-time monotone separators

Let h(G)=theta(complement(G)). Use its standard SDP formulation

    maximize  <J,X> = sum_ij X_ij
    subject to X symmetric PSD, trace(X)=1,
               X_ij=0 for distinct nonadjacent i,j in G.

Here J is the all-ones matrix. Adding an edge enlarges the feasible set,
so h is monotone. Permuting rows and columns establishes invariance.

If B is a clique of size w, X=1_B*1_B^T/w is feasible and has
objective w. If G has a proper q-coloring, express feasible X as a
Gram matrix of vectors v_i with sum_i ||v_i||^2=1. Within each color
class the vectors are mutually orthogonal. Writing z_c for their sum
within class c gives

    <J,X>=||sum_c z_c||^2 <= q*sum_c ||z_c||^2=q.

Hence omega(G)<=h(G)<=chi(G).

Use the established deterministic algorithm approximating theta to
rational additive accuracy epsilon in time polynomial in n and
log(1/epsilon). In this trace-one SDP the feasible affine space has
a known strictly feasible point I/n, a relative Frobenius ball of
radius 1/(2n) about it, and a Frobenius-norm upper bound one.
The approximation theorem is an external result; the finite checker
does not implement a polynomial-time SDP solver.

It follows immediately that the closure promise is in deterministic
promise-P by constant-accuracy approximation and a threshold between
k-1 and k. A polynomial-time reduction of an NP-hard language mapping
YES inputs into U_up and NO inputs into V_down would imply P=NP.
This implication does not unconditionally exclude such a reduction.

For total monotonicity, independently rounded approximations are
not sufficient. Following Tardos, take a rational one-sided approximation
h(G)<=g(G,eps)<=h(G)+eps, obtained by shifting a two-sided
eps/2-accurate approximation, and put

    eps=1/(100*n^2), H(G)=g(G,eps)+eps*|E(G)|.

Since (N+1)*eps<=1/100, h<=H<=h+1/100. For G' obtained by adding
one edge,

    H(G)<=h(G)+eps*(|E(G)|+1)
         <=h(G')+eps*|E(G')|<=H(G').

Thus H is exactly monotone despite approximation errors. The two
Boolean predicates

    f_low(G)  = 1[H(G)>=k-9/10],
    f_high(G) = 1[H(G)>=k-3/5]

are uniform-P functions on (G,k), globally monotone at fixed n,k, and
separate U_up,V_down. Their unrestricted circuit families are
polynomial-size. We do not assume the approximation implementation
returns identical approximations on isomorphic graphs; Section 4
handles symmetry separately.

## 3. Explicit rational gap witnesses

For n>=k+2, set r=k-3. Let G_* be the complete join of K_r and C5,
padded with isolates to order n. An empty K_0 block is omitted.
The active graph has k+2 vertices, clique number k-1 and chromatic
number k: C5 is triangle-free, 3-chromatic, and colors on joined
blocks must be disjoint.

We show the rational bounds

    k-4/5 <= h(G_*) <= k-3/4.                         (1)

Let A be the C5 adjacency matrix, A'=J-I-A its nonedge adjacency
matrix, also a 5-cycle. Counting length-two walks gives A^2+A-I=J.
On the all-ones orthogonal complement both A and A' have eigenvalues
among the roots of z^2+z-1=0. Their least eigenvalue is
-(1+sqrt(5))/2, greater than -5/3 and -18/11.

The matrix X=(5I+3A)/25 is PSD, trace one, zero on distinct
nonedges, and has objective 11/5. The matrix

    M=(9/4)I-J+(11/8)A'

is PSD, with eigenvalue zero on the all-ones vector and strictly
positive eigenvalues on its orthogonal complement. For any feasible
X', <M,X'>=9/4-<J,X'> is nonnegative, since the nonedge entries of
X' vanish and the inner product of PSD matrices is nonnegative.
Thus 11/5<=h(C5)<=9/4.

The SDP value h is additive on complete joins. Given feasible Gram
vectors with trace contributions lambda_i on the joined blocks,
sum lambda_i=1, and block values t_i, their total squared vector sum
is bounded by (sum_i sqrt(lambda_i*t_i))^2<=sum_i t_i.
For equality, take optimal trace-one Gram representations on each
block (compactness supplies optima), align their vector sums along
one common unit direction by orthogonal transformations, and scale
the vectors in block i by sqrt(t_i/sum_j t_j). All cross-block
entries are allowed, and the resulting feasible matrix attains
sum_i t_i. Adding isolated vertices leaves h unchanged when the
active graph is nonempty: the matrix must be block diagonal across
the nonedges joining the components, and the objective is a
trace-weighted average of their values. As h(K_r)=r for r>=1,
these observations establish (1).

Consequently f_low(G_*)=1 and f_high(G_*)=0, while full CLIQUE(G_*)=0.
The gap and strict margins hold after all vertex relabelings and
padding into the growing-k source regime. The checker verifies
explicit rational primal and dual matrices on the joined/padded
graphs by exact rational Schur complements.

## 4. Exact invariant nonuniform variants

For each n,k take the open intervals

    I_low=(k-19/20,k-9/10), I_high=(k-13/20,k-3/5).

Each is inside (k-1,k), has length 1/20 and is separated from the
interval (1). There are at most 2^N possible distinct h-values.
Place 2^N+1 equally spaced interior rational grid points in each
interval, with spacing Delta=1/(20*(2^N+2)). Each real h-value can
be at distance <Delta/3 from at most one grid point. Therefore
some grid point t in each interval has |h(G)-t|>=Delta/3 for all G.
The description length of t and Delta is O(N+log n).

Supply these thresholds as nonuniform advice. Approximate h to
accuracy Delta/6; log(1/Delta)=O(N) ensures polynomial bit complexity.
The sign of the comparison with t is now exact on every input.
The two resulting predicates 1[h>=t_low] and 1[h>=t_high] are
polynomial-size unrestricted families, exactly monotone, and
exactly invariant under all vertex relabelings. They agree on
both whole closures and disagree on G_* by (1). This does not
assert a uniform polynomial algorithm to find the threshold advice.

For growing k in the source range, a generic converter taking *every*
polynomial-size total monotone invariant closure separator to
polynomial-size robust source CLOs of locality <=1/16 and bounded
positive overlap would contradict the revised Krajicek--Oliveira
theorem. The same holds for an output requirement of negative overlap
O(n^c), c<3/8, by the repository's
[NEGATIVE_REJECTION_SATURATION.md](NEGATIVE_REJECTION_SATURATION.md)
under its stated assumptions. For zero-locality outputs the ordinary
monotone lower bound suffices. These are barriers to generic converters
with those output conditions, not a refutation of a converter
specific to full CLIQUE.

## 5. Exponentially many maximal gap graphs

A maximal K_k-free graph H is clique-free at parameter k but adding
any missing edge creates a k-clique. Its only K_k-free supergraph on
the same labeled vertices is H itself.

**Theorem.** For n>=k+2>=5 there exist at least 2^(n-k-2)
distinct labeled maximal K_k-free graphs with omega=k-1 and chi=k.

Fix an anchor clique A of size k-3 and five nonanchor representatives
w_0,...,w_4. Partition the remaining vertices into five nonempty parts
P_i containing w_i, assigning each of the n-k-2 extra vertices
independently to P_0 or P_1. Build the complete blow-up of C5:
include every edge between cyclically consecutive parts and none
within a part or between nonconsecutive parts. Join it to A.

The blow-up is triangle-free, has an edge, contains an induced C5,
and inherits a proper 3-coloring of C5. Every missing edge has a
common neighbor: within a part choose a neighboring nonempty part;
between two nonadjacent parts choose the intervening part. Adding
a missing edge creates a triangle and hence a K_k with the anchor.
There are no missing edges incident to the anchor. Thus the graph
has omega=k-1, chi=k and is maximal K_k-free.

Distinct extra-vertex assignments yield distinct labeled graphs:
a vertex in P_0 is adjacent to w_4 and not w_2, whereas one in P_1
is adjacent to w_2 and not w_4. The count follows. QED.
This is not a lower bound on the number of isomorphism types.

## 6. Deterministic full-function audit patching

Let f0 be any total monotone closure separator, e.g. f_high from
Section 2. Let Y,Z be arbitrary finite sets of queried labeled graphs
whose true full CLIQUE answers are one and zero, respectively.
Let M=|Y union Z|. Choose an H from Section 5 not in Z.

For any labeled graph a define the ordinary monotone guards

    T_a(x)=AND_{e in E(a)} x_e     [a subseteq x],
    Q_a(x)=OR_{e notin E(a)} x_e   [x not subseteq a],

with empty conjunction/disjunction conventions. Define

    f(x)=( f0(x) OR T_H(x) OR OR_{y in Y} T_y(x) )
                                AND AND_{z in Z} Q_z(x).    (2)

**Theorem (finite semantic patch).** The function f is globally
monotone, separates U_up,V_down, agrees with full CLIQUE on all
queries, and accepts the clique-free graph H. If the unrestricted
base circuit has s0 source-inclusive nodes, the patched circuit
uses at most s0+N+2+(M+1)*(N+1) nodes.

Proof: All added operations are monotone. A graph x containing
a k-clique is accepted by f0 and cannot be contained in any
clique-free z; all Q_z(x)=1. A (k-1)-colorable x is rejected by
f0 and cannot contain any y or H (which has chromatic number k).
Its OR is therefore zero. Every queried negative z has Q_z(z)=0.
At H, T_H=1 and no distinct K_k-free z contains H by maximality;
H is not in Z. Thus all exclusion clauses are one at H.
The size bound shares ordinary sources and two constants and
allows N+1 additional gates per added guard and connective. QED.

This construction is nonuniform if the query list and its true
answers are supplied as advice. Efficient generation of the
answers is not assumed. The patched function need not be invariant
under vertex relabeling; Section 4 is a separate result.

Run any deterministic adaptive output-only audit with full CLIQUE
as its oracle. If the transcript contains fewer than 2^(n-k-2)
queries, some H is unqueried. Apply (2) to its actual transcript.
Inductively the audit receives exactly the same answers on the
patched oracle, hence makes the same next queries and gives the
same decision, even though the oracle differs from CLIQUE.
For polynomially many queries the patched circuit remains polynomial
size, using the uniform-P base and nonuniform query advice.

Thus no deterministic polynomial-query output-only audit can
certify full CLIQUE against all polynomial-size monotone closure
separator families (arbitrary fixed polynomial size exponents),
even if it may query arbitrary off-promise graphs and compute
without a time limit between queries. The explicit overhead
does not promise to meet an externally imposed smaller size cap.
Against unrestricted-size total monotone closure separators, every
maximal gap graph in the family must be queried on a successful
certification transcript.

This does not establish randomized-test lower bounds against a
single fixed adversarial function: a seed-dependent patch is not
one fixed function fooling all random seeds. White-box circuit
audits and actual proofs of full-function correctness are not covered.

## 7. Finite verification and open obligation

Run tools/verify_clique_closure_audit.py. Local Python 3.13.5 execution
passed 3,208 graph/parameter closure cases; 20 maximal-gap families,
119 graph instances and 2,101 single-edge maximality checks;
44 rational joined/padded theta certificates with 6,314 exact matrix
support/dual checks; 40,960 monotonicity comparisons for error
compensation on a monotone sandwich proxy (not general theta);
75 threshold-grid fixtures; and 36 guard constructions with
864 adaptive answers, 671,744 whole-cube values, 4,997,120 cover
comparisons and 6,465 added gates. The small test base uses exhaustive
clique DNFs, not the polynomial theta algorithm. Mathematical proofs,
not the finite tests, establish the general statements.

The full-function route must use rejection of high-chromatic clique-free
graphs or other genuine full-function structure in a way not replaceable
by whole closure correctness, monotonicity, vertex symmetry alone, or
polynomial deterministic output checks. The current frontier, guarded
sunflower, and certificate lower bounds are for supplied robust CLOs.
A derivation from unrestricted full-CLIQUE circuits is still missing.
No independent external mathematical review is claimed.
