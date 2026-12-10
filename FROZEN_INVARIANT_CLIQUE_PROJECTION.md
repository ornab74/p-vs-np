# Exact frozen-invariant CLIQUE projection and helper-circuit lower bounds

## Scope

This continues [MAXIMAL_GAP_FAMILY_AND_RANDOMIZED_AUDIT.md](MAXIMAL_GAP_FAMILY_AND_RANDOMIZED_AUDIT.md).
Instead of just requiring theta(complement(G)) >= k, we construct an exact
monotone coordinate projection into a connected graph promise on which
the theta and chromatic numbers are both constant, and the clique number
is either K-1 or K. We further freeze these invariants after any bounded
number of vertex deletions. This gives a transfer of existing monotone
and robust CLO lower bounds to a specified helper-circuit model.
No literature priority or unrestricted lower bound is claimed.

Dependencies:
- Lovasz theta sandwich and the SDP join/union identities proved in
  [CLIQUE_CLOSURE_AND_FINITE_AUDIT_BARRIER.md](CLIQUE_CLOSURE_AND_FINITE_AUDIT_BARRIER.md).
- Krajicek--Oliveira, revised arXiv:1704.06241v3, Theorem 2:
  https://arxiv.org/html/1704.06241v3 . We use the proof-supported
  n^{Omega(sqrt(k)/d)} lower bound, not the stronger journal exponent.
- The five-cycle join gadget from the preceding checkpoint.
The exact value theta(C5)=sqrt(5) is classical; we give a short
certificate below to make the numerical identity self-contained.

## 1. A position expansion

Fix n>=k>=11, and integer r>=0. Let G be an arbitrary labeled
n-vertex graph. Form B_k(G) with k parts, each a copy of [n].
The only possible edges are between vertices (p,i),(q,j)
with p!=q and i!=j, and such an edge is present iff {i,j} is
present in G. Thus every output edge is an input coordinate or zero.
The parts are independent, so chi(B_k(G))<=k. Any clique projects
injectively to a clique in G, and any clique of G of order at most k
lifts by assigning its vertices distinct part indices. Consequently

    omega(B_k(G))=min(k,omega(G)).

In particular the full k-CLIQUE answer is preserved. The map is
an order embedding of the graph cube: it is coordinatewise monotone
and each original coordinate occurs at least once. For instance the
edge joining (0,i) and (1,j), i<j, is exactly x_{ij}.
A monotone coordinate selector recovers G from the expanded graph.

## 2. Exact constant theta and chromatic numbers

Write h(F)=theta(complement(F)). For the five-cycle C5 let A be its
adjacency matrix and A'=J-I-A its nonedge adjacency matrix; J is
the all-ones matrix. Both A and A' have eigenvalues 2 on the all-ones
vector and (-1 +/- sqrt(5))/2 on its orthogonal complement, from
A^2+A-I=J (and the same identity for A'). The trace-one matrix

    X = (I+((sqrt(5)-1)/2)*A)/5

is PSD, vanishes on distinct nonedges, and has objective <J,X>=sqrt(5).
For any feasible matrix Y the PSD dual certificate

    M = sqrt(5)*I - J + ((5-sqrt(5))/2)*A'

gives <M,Y>=sqrt(5)-<J,Y>>=0. The eigenvalue of M on the
all-ones vector is zero, and its least orthogonal eigenvalue is zero
by direct substitution of -(1+sqrt(5))/2. Thus h(C5)=sqrt(5).

Let J_k be the complete join of five copies of C5 and K_(k-11)
(omit the clique when empty). It has k+14 vertices and

    omega(J_k)=k-1,
    chi(J_k)=k+4,
    h(J_k)=k-11+5*sqrt(5)>k.

Here clique number, chromatic number, and h are additive under complete
join and take the maximum under disjoint union of nonempty graphs.
For h these identities follow from the SDP/Gram matrix argument in
the whole-closure note cited above: disjoint components force a
block diagonal feasible matrix, and joins allow alignment of scaled
block-optimal Gram vector sums. The sandwich bounds h(B_k(G))<=k.

Define the projection P_{n,k,r}(G) as the disjoint union of B_k(G)
and r+1 copies of J_k, followed by joining one new universal vertex
a. Write m=n*k+(r+1)*(k+14)+1 for the output vertex count and K=k+1.

**Theorem (frozen-invariant projection).** For every G, H=P(G) has

    omega(H) = k + 1[omega(G)>=k] in {K-1,K},
    chi(H) = K+4,
    h(H) = K-11+5*sqrt(5).

It is connected of diameter exactly two: the universal vertex joins
all vertices, and vertices from distinct prejoin components are
not adjacent. Every output edge is a fixed constant or a positive
copy of an original edge. The coordinate selector of Section 1
still inverts P on its image. The displayed formulas follow from
the union and join identities and the bounds on B_k(G). QED.

In particular distinguishing omega=K-1 from omega=K on this exact
level set of h and chi and diameter two is NP-hard as a variable
parameter promise problem. Ordinary CLIQUE with k>=11 is NP-hard
(e.g. join a fixed K_11 and increase k by 11), and the projection
with r=0 has polynomial output length. This is not an NP-hardness
claim for any fixed constant k or K. For any fixed polynomial r(n)
the output size remains polynomial. Conversely any unrestricted
polynomial-size circuit family correct on the projected promise
would yield polynomial-size unrestricted CLIQUE circuits by fixing
the same projection for each n,k; no separation is implied.

## 3. Bounded-deletion invariants

For any S of at most r output vertices, at least one of the r+1
disjoint copies of J_k survives intact. Every residual gadget is
an induced subgraph of J_k, so its chi and h are at most those of
J_k (for h extend the feasible matrix by zero rows and columns).
The surviving position graph is still k-colorable. Put
a_S=1 if the universal vertex survives, zero otherwise. Then

    chi(H-S)=k+4+a_S,
    h(H-S)=k-11+5*sqrt(5)+a_S.

The formulas hold for every input G and every such S simultaneously.
In particular every permitted deletion avoiding a has exactly the
same two invariant values, even if S is selected using G.
For fixed S allowing deletion of a the values depend only on
whether a is removed, not on G. An adaptive protocol whose choices
depend only on previous helper answers and fixed advice therefore
has the same transcript on every projected input. We do not allow
a graph-dependent selection of whether to delete a as a free
channel of extra information, or arbitrary deletion sets of
unbounded size.

## 4. Lower bound for monotone graph circuits with invariant helpers

Define the following restricted model at fixed n,k,r. The raw graph
coordinates enter a fan-in-two AND/OR DAG only positively. It may
also use arbitrarily computed helper bits obtained solely from the
exact values of chi and h on H-S for any fixed list of subsets S of
size <=r, together with fixed advice; or from an adaptive helper
protocol whose choices depend only on previous helper answers and
fixed advice. Helpers may be negated, thresholded, or subjected to
arbitrary computation, with no bound on their internal cost. The
outer DAG is monotone in the raw graph coordinates and in its
independent local oracle inputs (if present). Invariant helpers
cannot see raw graph coordinates except through the stipulated
answers. The helper bits are constants on P's entire image by
Section 3. The same conclusion holds for helper bits computed only
from invariant answers on any nonanchor-deleting subsets with
|S|<=r, as all those answers are equal; graph-dependent subset
descriptions are not additional helper inputs.

Suppose the DAG separates P(U_{n,k}) and P(V_{n,k}), where U is
the pure k-clique hard set, V is the complete onto-(k-1)-partite
hard set, with their source probability measures pushed forward.
Fix the invariant helper bits to their constant image values and
substitute each graph input by its projected literal or constant.
The resulting ordinary monotone DAG (if no local oracles) has
size at most s+2 in the source-inclusive model, merging duplicate
sources and optionally adding two constant nodes. It separates
U,V. By the classical source lower bound (also the oracle-free
case of revised Krajicek--Oliveira Theorem 2 with d=1), for
11<=k<=n^(1/4),

    s+2 >= n^{Omega(sqrt(k))}.

This lower bound even grants exact chromatic-number helpers for
free, though computing chromatic number on arbitrary inputs is
itself hard. It applies to any circuit correct on the full
frozen-invariant promise, since that contains the projected hard
sets. For r=0 and k=floor(n^(1/4)), m=Theta(n^(5/4)), this is

    s+2 >= exp(Omega(m^(1/10)*log(m))).

For r polynomial in n and growing k the bound is superpolynomial
in m. It is not a lower bound for arbitrary circuits with negated
raw graph variables.

## 5. Exact robust CLO pullback

Now allow independently promised monotone local oracle inputs to
the outer DAG, with each positive and negative promise side
contained in P(U) and P(V), respectively. Robustness is required
on those hard sets for all admissible monotone oracle functions.
The same fixed invariant helpers are permitted. Let U'_j,V'_j be
the promise sides and define U_j=P^{-1}(U'_j), V_j=P^{-1}(V'_j).
The selector L taking one representative copy of each original
edge from the position graph satisfies L(P(G))=G on the entire
cube and is monotone. For any admissible source oracle f_j, the
function f_j composed with L is an admissible target oracle
(extend f_j monotonically to the source cube if initially partial).
Thus a target robust DAG after coordinate substitution is robust
for every source oracle interpretation, with the pulled-back
promise sides. This argument does not claim that arbitrary extra
promises outside the image can also be preserved.

Since P is injective, the pulled-back product distribution gives
exactly the same oracle-union locality mu as the pushed-forward
distribution. Each positive and each negative input belongs to
exactly the same number of promises as its image, so both overlap
parameters are preserved. The number of oracle sources does not
increase, and the outer DAG after substitution has size <=s+2.
By the revised source theorem, in the source regime mu<=1/16
and A_d (maximum positive overlap <=d),

    s+2 >= n^{Omega(sqrt(k)/d)}.

For bounded d and growing k this is superpolynomial in m for
polynomial r. The preceding source-specific negative-rejection
and certificate constraints can also be applied to this pulled-back
DAG with their original hypotheses and measures; no new exponent
for unrestricted CLOs is claimed. Crucially the measure is the
pushed-forward source product, not the uniform measure over all
graphs of order m satisfying the new promise.

## 6. Implication for the full-function conversion

A correction architecture that combines unrestricted computations
of just these global invariants with a polynomial-size monotone
graph DAG cannot compute full CLIQUE in the growing-k range.
Even exact invariant queries on near-full induced subgraphs, in
the stated model, do not repair the problem. The full-function
specific converter would need to permit richer graph-dependent
information or show how to control the arbitrary nonmonotone
uses of raw coordinates. We have not derived that control from
an unrestricted CLIQUE circuit.

This conclusion is a restricted-model lower bound by explicit
projection and an existing source theorem. It neither proves that
all polynomial-size unrestricted circuits can be converted into
this model, nor proves P != NP or NP not subseteq P/poly.

## 7. Finite checks

Run tools/verify_frozen_invariants.py. Its exhaustive small
position-graph search and larger structural checks cover the
coordinate projection, exact inverse, clique witnesses, gadget
coloring, universal vertex and surviving-copy property. It does
not compute general theta SDPs or establish any asymptotic lower
bound by testing. The first local version timed out on large
expanded clique-number searches; the final version retains
exhaustive small cases and uses structural and lifted-witness
checks on larger instances. No independent external review
has been performed.
