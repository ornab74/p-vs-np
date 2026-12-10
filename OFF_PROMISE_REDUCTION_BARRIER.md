# Off-promise isolation in a padded SAT-to-CLIQUE reduction

> **Stronger later barrier:** [CLIQUE_CLOSURE_AND_FINITE_AUDIT_BARRIER.md](CLIQUE_CLOSURE_AND_FINITE_AUDIT_BARRIER.md) applies the classical theta/Tardos separator to the entire monotone closures and gives a finite-transcript patch on maximal clique-free high-chromatic graphs. Whole closure correctness, global monotonicity, vertex symmetry alone, or polynomial deterministic black-box answer checks do not establish full CLIQUE correctness. The patch is not asserted to be invariant or to fool all random seeds.

## Scope and claim

A standard NP-hardness reduction into CLIQUE need not send any input into
the pure-clique and multipartite graphs used in a monotone circuit lower
bound. This note gives a polynomial-time SAT-to-CLIQUE reduction whose
entire range is outside both source hard sets, even though its k parameter
lies in the required growing range.

Moreover, two explicitly polynomial-size unrestricted Boolean circuit
families agree on every source hard input while disagreeing on every
output of that reduction. Hard-pair-only correctness cannot constrain
the behavior of general circuits on this separate NP-hard reduction image.

This is a barrier to a proposed *transfer*, not a statement that the
source lower bound is false. It does not prove or disprove P versus NP.

## 1. Reduction with fixed marker and polynomial padding

Let Phi be a 3CNF formula with m>=3 nonempty clauses, each of length
at most three. Repeat the first literal to fill every clause to
exactly three occurrence slots. This leaves satisfiability unchanged.
Rename variable indices densely if necessary.

The usual occurrence graph has one vertex for each of these 3m literal
slots. Two slots are adjacent precisely when they come from distinct
clauses and their literals are not complementary. It contains a clique
of size m iff Phi is satisfiable. A satisfying assignment permits one
true literal from each clause. Conversely, an m-clique must use exactly
one slot from each clause and cannot include complementary literals;
their choices extend to an assignment satisfying every clause.

Add a completely disjoint marker edge between two new vertices

    a=3m, b=3m+1,

and one designated isolated vertex z=3m+2. Pad with further isolates
to the exact graph vertex count and clique parameter

    n=(3m+3)^4,     k=m.                                (1)

The new marker component is K_2, too small to contain K_k since k>=3.
Isolated vertices cannot participate in a k-clique either. Thus the
full output G(Phi) satisfies

    Phi is satisfiable  iff  G(Phi) contains a K_k.   (2)

The adjacency vector length is binom(n,2)=O(m^8), so the reduction is
uniform polynomial-time. It satisfies k<=n^(1/4) and
n-1>binom(k,2). For sufficiently large m the explicit n>=2^256
threshold in the source distributional theorem holds as well.
NP-hardness on arbitrarily large m is preserved by padding formulas
with tautological clauses.

## 2. The entire output image avoids source hard inputs

Let U_{n,k} consist of the *pure* graphs with exactly the edges of
one K_k and all remaining vertices isolated. Let V_{n,k} consist
of complete (k-1)-partite graphs with exactly k-1 nonempty parts.

**Theorem (off-promise isolation).** For every 3CNF Phi in the
construction above,

    G(Phi) is not in U_{n,k} union V_{n,k}.           (3)

**Proof.** The isolated vertex z proves G(Phi) not in V_{n,k}.
Any complete multipartite graph with at least two nonempty parts has
no isolated vertex: every vertex is connected to all vertices of a
different nonempty part. The disjoint marker component K_2 proves
G(Phi) not in U_{n,k}. A pure K_k graph, for k>=3, has only one
nontrivial connected component, namely K_k, and cannot contain a
second disjoint K_2 component. QED.

This remains true for satisfying and unsatisfying formulas alike.
Even after placing CLIQUE in the source theorem's allowed parameter
range, the NP-complete reduction image can be completely off-promise.

## 3. Polynomial-size classifiers that agree on the promise and disagree on every reduction output

For the padded n,k let c=binom(k,2) and define

    D(x)=1[ number of present graph edges <= c ].

This function has polynomial-size unrestricted circuits, e.g. by
dynamic programming a threshold over the N=binom(n,2) input edge
bits with O(N(c+1)) AND/OR gates, then complementing the output.

Every pure positive graph has exactly c edges, so D=1 there.
Every negative complete (k-1)-partite graph has at least n-1
edges, so D=0 there because n-1>c. Thus D correctly separates
the entire source hard pair, though it does not compute the
full CLIQUE function.

Define a marker predicate M(x), for the fixed indices a,b,z in (1):
- the edge (a,b) is present;
- every other edge incident to a or b is absent;
- every edge incident to z is absent.

M has an ordinary unrestricted circuit with O(n) edge literals.
It equals one on **every** output G(Phi). It equals zero on
every pure K_k graph: if edge (a,b) belongs to a K_k with
k>=3, the endpoints have additional clique neighbors, so
the isolation condition fails. It equals zero on every
complete multipartite source negative because z has a
neighbor in another nonempty part.

Now define two unrestricted circuit families

    F_0(x)=D(x),
    F_1(x)=D(x) XOR M(x).                              (4)

Both have polynomial size in the input width. Both correctly
and identically separate the source hard sets U,V. Yet

    F_0(G(Phi)) != F_1(G(Phi))                         (5)

for every formula Phi, because M(G(Phi))=1. Neither F_0 nor
F_1 is asserted to solve SAT on the reduction image. Equation
(5) instead proves that the values on the source hard promise
fail to determine *any particular* answer on that image,
even within polynomial-size unrestricted circuit families.

The source ordinary monotone lower bound is untouched:
both F_0 and F_1 use negations, so their existence does not
conflict with a lower bound for monotone circuits on U,V.

## 4. What an alternative proof route would require

The preceding facts defeat a naive plan:

    polynomial ordinary circuit for a source hard-pair promise
      -> low-locality robust CLO on the same promise
      -> monotone lower-bound contradiction
      -> P != NP.

That plan is already false before any P versus NP assumption:
the density separator D exists unconditionally. The isolated
NP-hard reduction image shows why the reduction from SAT does
not repair this missing premise.

Two routes remain conceptually possible, but unresolved:

1. **Full-function route:** assume a polynomial-size circuit for
   the full CLIQUE decision function (or the equivalent full
   SAT language), and use its behavior on *all graph inputs*
   to derive a robust source-CLO representation with bounded
   total size, locality, overlap, and correct distribution.
   The off-promise marker constructions do not compute full
   CLIQUE, so this stronger hypothesis avoids this particular
   counterexample. No such compilation theorem is proved here.

2. **Alternative unrestricted lower bound:** establish an
   unrestricted circuit lower bound or uniform time lower
   bound by a different method. Known circuit lower bounds
   for monotone models, shallow models, or a restricted
   negation budget do not automatically imply an NP lower
   bound. An independent route must specify its own exact
   target and missing step.

This note identifies a necessary distinction, not an
impossibility theorem for every imaginable route.

## 5. Executable reference check

Run tools/verify_off_promise_reduction.py with standard Python.
It checks the exact 3SAT-to-CLIQUE equivalence on all 4,096
three-clause formulas over two variables (3,772 satisfiable and
324 unsatisfiable), and 300 additional formulas with four to
six clauses. It verifies the fixed marker, isolate, parameter
padding, and disagreement of F_0,F_1 on every tested reduction
image.

Separately, on a small n=12,k=3 analogue of the source hard
pair, it enumerates all 220 pure cliques and 2,047 distinct
onto-coloring negative graphs to check F_0=F_1 with the
correct promised outputs. The smaller n is for feasible
enumeration; the theorem uses the padded n in (1) and the
written proof for all formula sizes. The checker is finite
evidence, not a proof of an asymptotic complexity separation.
