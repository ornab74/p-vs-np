# Quadratic maximal-gap family, cheap downward guard, and randomized audit barriers

## Scope and provenance

This extends [CLIQUE_CLOSURE_AND_FINITE_AUDIT_BARRIER.md](CLIQUE_CLOSURE_AND_FINITE_AUDIT_BARRIER.md).
We use its definition h(G)=theta(complement(G)), its join-additivity proof,
the rational bound h(C5)>=11/5, and its uniform-P total monotone Tardos
separator f0=1[H(G)>=k-3/5] with H(G)>=h(G).
The matching/independent-set construction for maximal triangle-free graphs is
classical; see Balogh--Petrickova, *The number of the maximal triangle-free
graphs* (2014), https://arxiv.org/abs/1409.8123, and Balogh--Liu--Petrickova--
Sharifzadeh (2015), https://arxiv.org/abs/1501.02849.
The additional feature below is a fixed-label independent-choice family
with a cheap downward-closure guard and a theta value on the YES side.
No literature-priority claim or unrestricted circuit lower bound is made.

## 1. An explicit independent-choice maximal triangle-free family

Let m>=4, d=m-3, l=ceil(log2 d), w=4(2+2l), and b>=w.
On L=2m+b labeled vertices, take a matching A of m edges
(a_i0,a_i1), i=1,...,m, and an independent set B of b vertices.
Every B vertex chooses one endpoint of each matching edge, with a
binary row of length m specifying these choices. No other edges occur.

Reserve w B vertices for fixed witness rows. Use every concatenation
of an even-parity three-bit prefix (000,011,101,110) and a d-bit
suffix from the following indexed list: all zero, all one, and the
l binary digit rows of the column indices 0,...,d-1 and their
complements. Retain multiplicities if any rows coincide.
Every remaining B vertex has prefix 000 and an independently arbitrary
d-bit suffix. The family has exactly 2^[d(b-w)] labeled graphs.

**Lemma.** Every graph in the family is maximal triangle-free and
has clique number 2 and chromatic number 3.

Proof. A triangle would require a B vertex to choose both endpoints
of a matching edge, which it never does. At least one edge exists.
For a missing edge between B and A, the chosen matching partner is
a common neighbor. For two B vertices, their even-parity prefixes
cannot be complementary (three is odd), so they agree in a prefix
coordinate and have a common neighbor. For endpoints of two distinct
matching edges, all four patterns occur among the witness rows:
for two prefix positions use the four even prefixes; for one
prefix and one suffix position use the Cartesian product with the
constant suffixes; for two suffix positions use the constants and
a digit distinguishing their distinct column indices, together
with its complement. Thus every missing edge has a common neighbor.
Adding any missing edge creates a triangle. The graph is
3-colorable by assigning colors 0 and 1 to opposite endpoints
of all matching edges and color 2 to B. It is not bipartite:
choose two distinct matching edges i,j and rows with choices
(i,j)=(0,0),(1,0). These rows, the endpoints of edge i, and the
0 endpoint of edge j form a five-cycle. Therefore chi=3. QED.

## 2. Quadratic family of maximal gap graphs accepted by theta

For k>=13, join each graph from Section 1 with five disjoint C5
blocks and a clique K_(k-13) (omit the latter when empty). Here
"join" includes all cross-block edges, including edges between
each pair of cycle blocks. The resulting graph has n=L+k+12 vertices.
Clique and chromatic numbers add under join, so

    omega(H)=2+10+(k-13)=k-1,
    chi(H)=3+15+(k-13)=k+5.

Any missing edge is within a triangle-free maximal block. Adding it
creates a triangle there; taking maximum cliques in the remaining
blocks gives K_k. Thus H is maximal K_k-free. Moreover

    h(H)>=2+5*(11/5)+(k-13)=k.

Consequently the uniform-P separator f0 above accepts every H,
although full CLIQUE rejects every H.

For given n,k set L=n-k-12, m=floor(L/4), b=L-2m. Whenever
m>=4 and b>=w, the family F has exact cardinality

    T=2^[(m-3)(b-4(2+2 ceil(log2(m-3))))].

As L grows the exponent is L^2/8-O(L log L). For growing k<=n^(1/4)
it is (1/8-o(1))*n^2. This is a lower bound for the indicated
fixed-label family, not a new asymptotic enumeration of all
maximal K_k-free graphs. It also gives at least T/n! isomorphism
classes, but the guards below use the designated labels.

## 3. Exact inexpensive downward-closure guard

Let E_fixed be all mandatory edges of the family, let P_1,...,P_t
be the disjoint pairs of edge coordinates associated with free
choices (t=d(b-w)), and let E_forbid be every other coordinate.
Each H consists of E_fixed and exactly one edge from each P_j.
A graph X is contained in some H if and only if it has no forbidden
edge and contains at most one edge from each P_j. Indeed, choose
a compatible endpoint in each pair independently and add all
mandatory edges. Hence the monotone guard

    D(X)= OR_{e in E_forbid} x_e
          OR OR_{P_j={a,b}} (x_a AND x_b)

is exactly 1[X is not contained in any H in F]. With N=binom(n,2),
D has O(N) fan-in-two gates; all templates are uniformly computable
in polynomial time in n. No advice depending on the input is needed.

Put g=f0 AND D. Since a graph with K_k cannot be contained in
any H, g accepts every positive. Since f0 rejects every
(k-1)-colorable graph, so does g. It also rejects the entire
downward closure of F. Thus even adjoining this quadratically
exponential set of maximal, high-theta gap negatives (and every
subgraph thereof) to the closure promise leaves a uniform-P total
monotone separator. This is a fixed-label promise, not the union
over every vertex relabeling. The simple guard does not identify
full CLIQUE; there may be other false positives.

**CNF correction barrier.** If R is any CNF on the original N
coordinates (negative literals allowed, no auxiliary variables),
and f0 AND R accepts every K_k-containing graph and rejects every
H in F, then R has at least T clauses. In fact f0(H)=1, so some
clause of R is false at H. If a clause is false at distinct
H,H', it remains false at their edge union: its positive literals
are absent from both and its negative literals have their
coordinates present in both. But H union H' strictly contains
H (distinct maximal negatives are incomparable), hence contains
K_k. All clauses must be true there. Contradiction. The same
reasoning gives T clauses for any variable-only CNF separating
these positives and negatives without the base f0.
The O(N)-gate repair D itself is a monotone DNF; this illustrates
why an exponential clause count cannot be promoted to an
unrestricted DAG lower bound.

## 4. Randomized exact audit lower bound on the enlarged promise

For each H in F put T_H(X)=AND_{e in H} x_e and g_H=g OR T_H.
The two total monotone functions g and g_H differ on precisely
one labeled graph, H. At H, g=0 and T_H=1; at any strict
supergraph of H, full CLIQUE=1 by maximality and g=1. Everywhere
else T_H=0. All g_H still separate the original two closures
because a (k-1)-colorable graph cannot contain H. They violate
the enlarged promise only at H. The base g is uniform-P and each
g_H has polynomial unrestricted circuit size, with O(N)-bit
nonuniform advice H and O(N) extra gates.

Let an arbitrary adaptive randomized output-only auditor have
acceptance probability at least c on g, and at most s on each
g_H, where c>s. Allow arbitrary off-promise queries and
unbounded computation between queries; it cannot inspect circuit
descriptions. Let q bound the expected number of queries made
on g. Use the same random seed on g and g_H: transcripts and
decisions coincide until H is queried. Thus

    c-s <= Pr_seed[H queried on g].

Sum over H in F. For each seed the number of distinct family
members queried is at most the number of queries, so

    q >= (c-s)*T.

In particular a constant completeness/soundness gap requires
2^[(1/8-o(1))*n^2] queries in the growing-k regime (constant
factors do not affect this exponent). This uses a single fixed
adversarial g_H for the randomized audit, not a seed-dependent
choice of oracle. It is unconditional for the stated enlarged
promise and exact correctness, not for testing distance at least
a fixed epsilon, or white-box verification.

**Full-CLIQUE conditional version.** Write C for full CLIQUE
itself. For each H in F, C_H=C OR T_H differs from C only at H
by the same maximality argument. If C has a supplied circuit of
size S, C_H has size at most S+O(N) and is monotone as a function
and a closure separator. Any randomized output-only audit accepting
C with probability >=c and rejecting all such C_H with probability
<=s requires q >= (c-s)*T on C. Thus if full CLIQUE has polynomial
unrestricted circuit size (e.g. under NP subseteq P/poly), exact
randomized output-only certification against all polynomial-size
closure separators is exponentially query-hard. This does not
establish the unconditional polynomial-size full-function audit
lower bound: no small full-CLIQUE circuit is known. It also does
not assert the patches meet an externally fixed smaller size cap.

## 5. Exact projection into the theta-blind slice

A different fixed gadget shows that the full-function problem
restricted to theta>=k and chi>=k is not made easier by that
promise. For k>=11, let J_k be the complete join of five C5 blocks
and K_(k-11), with the clique omitted if empty. It has k+14
vertices, omega=k-1, chi=k+4, h>=k. Map a graph G to the disjoint
union G plus J_k, leaving k unchanged. All added coordinates are
constants, and the original coordinates are unchanged. Then

    CLIQUE_(n+k+14,k)(G disjoint-union J_k) = CLIQUE_(n,k)(G).

The clique number of a disjoint union is the maximum of the two
clique numbers; chromatic number and h are also maxima (for h use
the block diagonal feasible matrices as in the preceding note).
Thus every output graph has h>=k and chi>=k, including NO graphs,
and f0 accepts every output. This is an exact uniform monotone
projection, preserving the original CLIQUE difficulty on this
slice. Variable-k CLIQUE restricted to k>=11 is NP-hard by the
usual constant-clique join padding: join K_11 to G and increase
the threshold by 11. Therefore the theta-blind promise version is
NP-hard, without assuming a complexity separation. Unlike the
small fixed-label family above, this slice contains images of
arbitrary full-CLIQUE instances. The projection does not produce
an unrestricted-to-CLO compiler or a lower bound on unrestricted
circuits.

## 6. Verification and open obligation

Run tools/verify_maximal_gap_family.py. It checks the graph
construction, triangle-freeness, nonbipartiteness, proper
three-colorings, explicit K_k witnesses after adding every
missing edge, independent-choice guard truth tables, point
patching, and adaptive coupling in finite oracle models.
It does not implement a theta SDP solver, nor an unrestricted
circuit lower-bound proof. The written arguments establish the
general claims. The remaining full-function-specific conversion
to useful robust CLOs is still open. P versus NP and NP not
subseteq P/poly remain unproved; no independent external
mathematical review is claimed.
