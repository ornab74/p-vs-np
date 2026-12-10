# Exact reached-pair KW compiler and diagonal-cover obstruction

> **Later depth-sensitive counterpart:** [KW_TRANSCRIPT_UNFOLDING.md](KW_TRANSCRIPT_UNFOLDING.md) unfolds the deterministic KW transcript tree (rather than shared reach neighborhoods), giving an exact-locality robust CLO of size <=2^(D+1)-1 and A_{2^B}. This supplies a source depth--defect tradeoff, but the size may be exponential in D; the zero-defect scan barrier still refutes generic polynomial compression.

> **Superseding result:** [ZERO_KW_DEFECT_SCAN_BARRIER.md](ZERO_KW_DEFECT_SCAN_BARRIER.md) gives a universal linear-overhead, function-preserving zero-reached-defect wrapper, and refutes the generic hard-set-only conversion to a small robust CLO of comparable locality even when the outer circuit may be redesigned. The full CLIQUE function-specific conversion remains unproved. A useful invariant must also constrain reachability or consistency complexity.

## Status and scope

This note supplies a conditional, explicit circuit-to-CLO conversion for the
actual deterministic Karchmer--Wigderson (KW) descent of a negation-normal-form
DAG. It preserves the exact reversed-pair relation, without needing a
communication-complexity assumption on membership in reached paths. The size
cost depends on the number of distinct reachability neighborhoods. A second
construction shows that this parameter and the rectangle count needed to cover
the actual reversed pairs can be exponential even in an easy small circuit.

The general protocol/CLO correspondence is due to Krajicek
([Randomized feasible interpolation and monotone circuits with a local oracle](https://arxiv.org/abs/1611.08680)).
The construction below instead refines the explicit deterministic reach
relations of a supplied DAG and proves robust correctness directly by
induction. It makes no novelty claim. The unrestricted CLIQUE conversion,
T7b, T7ac and T10 remain open or unestablished. The subsequent scan barrier refutes generic T7f even without requiring a cover of actual reversed pairs; the full-function CLIQUE-specific conversion remains open.

## 1. Input and exact reach relations

Let U,V be nonempty finite subsets of the N-dimensional Boolean cube with
no u in U, v in V such that u <= v coordinatewise. Let C be an NNF AND/OR
DAG with binary internal nodes, literals x_i or NOT x_i, and constants.
It has s nodes counting sources and separates U,V. Fix the first eligible
child rule at every gate (or any fixed local choice depending only on the
input of the selecting player). At OR Alice uses u to choose a true child;
at AND Bob uses v to choose a false child. The current gate always has
value 1 on u and 0 on v. A reached constant is impossible.

For each original gate g define

~~~
E_g = {(u,v) in U x V : deterministic descent visits g}.
Q_g(u) = {v : (u,v) in E_g}.
~~~

Discard empty rows. Partition the remaining positives by identical Q_g(u).
Write their nonempty classes as (P_{g,j},Q_{g,j}), j=1,...,w_g. Then

~~~
E_g = disjoint union_j P_{g,j} x Q_{g,j}.
W_row = max_g w_g.
~~~

The positive classes at a given g are disjoint. The root has exactly one
class (U,V). Define W_col symmetrically by the distinct nonempty column
neighborhoods. Both are at least one. These are parameters of the supplied
representation and fixed choices, not invariants of its output function.

Let Rev be the set of pairs terminating at a negative literal. For any
specified product measure the reached-path defect is delta=Pr[Rev].

## 2. Exact row-class compiler

**Theorem.** There is a robust monotone CLO separating U,V with at most
2 s W_row^2 nodes and at most s W_row oracle inputs. Its oracle-rectangle
union is exactly Rev, so its locality is exactly delta. The construction works
on general monotonically separable hard sets, not just antichains.
A symmetric construction has the same bounds with W_col.

**Proof.** Process the original gates in child-before-parent order. For every
nonempty class (P,Q) of gate g build one output H_{g,j}, reusing earlier
outputs, with the following contract: it accepts every u in P and rejects
every v in Q, for every admissible choice of all new oracle functions.
All promise rectangles have their sides inside U,V, so admissible total
monotone interpretations exist (e.g. the upward closure of their positive
side).

At a positive literal x_i the invariant directly gives x_i=1 on P and
x_i=0 on Q. Use this ordinary input. At a negative literal introduce a fresh
oracle with rectangle P x Q; its promised behavior gives the contract.
No constant has a nonempty reachability class.

At an OR gate with children h_0,h_1, split P into P_b according to Alice's
local selection. For each nonempty P_b, include the outputs of all classes
of h_b whose positive side intersects P_b. For any such class, a positive
in that intersection reaches g with every v in Q and takes branch b.
Consequently its entire child-row neighborhood contains Q. The class's
output therefore rejects Q. Every u in P belongs to one selected child
class and is accepted there. OR the included outputs. This uses at most
2 W_row children and gives the contract.

At an AND gate split Q into Q_b according to Bob's local selection. For
each nonempty Q_b, OR the outputs of all child classes of h_b whose
positive side intersects P. Every u in P reaches h_b with every v in Q_b,
so those outputs each reject Q_b and together accept P. AND the one or two
resulting branch outputs. This accepts P and rejects all of Q. The use of
an OR inside each Bob branch is essential: a child may split the parent
positive class into several different row classes.

Every selected child class was already constructed, so this remains a DAG.
Each internal class adds at most 2 W_row-1 binary gates. Each leaf class
adds at most one source node, with ordinary sources reusable. There are
at most s W_row classes. Thus the bound 2 s W_row^2 holds, and at most
s W_row oracle sources are needed. At the root the contract gives exact
robustness. Each reversed leaf's class rectangles partition its actual
reach relation. The union of those relations is exactly Rev. QED.

The column version follows by complementing all ordinary inputs and swapping
the positive and negative domains: use the NNF dual (swap AND/OR, flip
constants, preserve literal signs), which computes 1-C(1-x) and has the
same deterministic paths with the players exchanged. Apply the row
construction, then dualize back, exchanging and complementing the promise
sides. A monotone oracle f transforms to the monotone function 1-f(1-x);
this is a bijection between the admissible oracle families. Size and exact
rectangle-union containment in both directions are preserved. Thus either
bound is available independently.

### Positive overlap and source consequences

In the row construction, each u belongs to at most one positive oracle
side for each reversed literal node. In fact its overlap is exactly the
number of reversed literal nodes reachable by that u for some v. Let d
be the maximum of this number. Then the compiled CLO satisfies A_d.
For the column construction this particular overlap assertion need not hold.

Apply the source distributional theorem in
[SOURCE_DISTRIBUTIONAL_MONOTONE_BOUND.md](SOURCE_DISTRIBUTIONAL_MONOTONE_BOUND.md).
In its exact onto-coloring source regime, put L_0=n^(floor(sqrt(k))/16).
If 2 s W^2 <= L_0 for either choice of W, then the compiled size and
rectangle count imply

~~~
s W delta >= 1/16.
~~~

Indeed, the previously proved necessary R*mu>=1/16 applies with
R<=s W and mu=delta. This does not supply a useful lower bound on
arbitrary circuits when W is exponential.

For the row variant at delta<=1/16, the published A_d lower bound in
the source parameter regime additionally gives
2 s W_row^2 >= n^(Omega(sqrt(k)/d)), when d>=1; when d=0 use vacuous
A_1 instead. In particular polynomial s and W_row and d=o(sqrt(k))
would contradict the lower bound for growing k. The source assumptions
and all quantitative hypotheses must be established before invoking it.
The average certificate-load theorem also implies, for a polynomial-size
compiled CLO in that regime, that a positive input reaches
Omega(sqrt(k)) distinct reversed leaf nodes on average (over positives).
These are conditional constraints, not a normalization of arbitrary NNF
DAGs. The algorithm explicitly enumerates hard pairs; it is not a
polynomial-time compiler on succinct hard domains.

## 3. Exponential obstruction for a small supplied representation

For an integer t>=1 let M=2^t. Encode a tag a in {0,1}^t by the t pairs of
ordinary bits (a_i,b_i) with b_i=1-a_i. Add bits z,w. For every tag a
define

~~~
u_a=(a_1,b_1,...,a_t,b_t,1,0)
v_a=(a_1,b_1,...,a_t,b_t,0,1).
~~~

Use uniform measures on both sides. All 2M points have Hamming weight
t+1, so even their union is an antichain. The ordinary one-input circuit
z separates them.

We give a small NNF DAG computing z on the entire cube, with a programmed
deterministic descent. Define

~~~
H = (NOT w AND z) OR z.
~~~

The indicated first-child order is important: the conjunction is first
at the OR, and NOT w first in the conjunction. On all hard pairs, descent
starting at H terminates at NOT w, a reversed literal. Algebraically H=z.

Starting at the last stage, build t successive wrappers around H. If F is
the already constructed continuation, define the next stage by

~~~
B_1 = (z OR a_i) AND F
B_0 = (z OR b_i) AND F
G   = (B_1 AND a_i) OR B_0.
~~~

The written operand order is the child order (B_1 first at its AND).
The continuation F is a shared node, not a duplicated expression.
Since F=z pointwise, both B_1 and B_0 equal z by absorption, and G=z.
The full wrapper has 2t+2 literal sources and 6t+2 internal gates, hence
8t+4 nodes. Only NOT w is a negative source.

On a hard pair, Alice's choice at G selects B_1 exactly when a_i(u)=1.
If she selects its AND branch, Bob immediately chooses B_1 because
B_1(v)=0. Otherwise the chosen branch is B_0. At the selected B_b,
Bob chooses its first OR child precisely when the tag bit of v fails
to match b; Alice then selects z, which is an ordinary monotone witness.
If the tags agree at this coordinate, Bob must choose F. After all t
stages, precisely the matching-tag pairs enter H. Thus

~~~
Rev = {(u_a,v_a) : a in {0,1}^t}
delta = 1/M = 2^(-t).
~~~

The reach relation at H has M different singleton row neighborhoods and
M different singleton column neighborhoods. Therefore both W_row and
W_col are at least 2^t despite the linear-size original DAG. The number
of bad leaf nodes is only one. Merely bounding the number of negative
literal nodes, even by one, does not bound the rectangle count of their
actual reached relations.

## 4. Comparable-locality rectangle covers need exponentially many rectangles

Let R nonempty rectangles A_j x B_j cover the diagonal Rev above, not
necessarily exactly. Assign each diagonal pair to one rectangle that contains
it; let G_j be the resulting disjoint groups of tag labels, including empty
groups if needed. The rectangle assigned group G_j contains the full
square {u_a:a in G_j} x {v_a:a in G_j}. These squares are disjoint across
groups. Under the uniform product measure the locality mu of the cover is
at least

~~~
sum_j |G_j|^2/M^2 >= 1/R,
~~~

by Cauchy--Schwarz. This bound is attained when the labels can be equally
partitioned into R groups, taking their squares. For R>M one can simply
use M singleton diagonal rectangles, and the lower bound remains valid.

Consequently, any cover containing all reversed pairs and having
mu<=c delta for a constant c>=1 needs R>=M/c=2^t/c.
Exact union equality (c=1) needs M rectangles. This applies even if the
cover is permitted to add arbitrary pairs outside the error relation.

This refutes a generic inference from low deterministic defect alone to a
polynomial-size rectangle cover of comparable locality containing every
reversed pair. In particular a compiler required to retain that cover cannot
have both polynomial size and comparable locality for this family.
It does **not** refute an unrestricted existence theorem allowing the
compiler to discard the supplied descent and redesign the separator.
Indeed the same function in the example is z, a one-node exact monotone
separator with no oracles. Nor does the tagged domain constitute a
counterexample on the source CLIQUE hard distribution. A source-specific
normalization still needs to prove a bound on a useful reachability
complexity or choose a different representation, not infer it from the
defect mass.

## 5. Verification

Run python tools/verify_kw_reachability.py. The independent finite reference
compiler constructs row and column variants, checks every transition's set
inclusion, verifies exact equality of the promise union and actual reversed
pairs, and checks robustness with the two extremal monotone oracle families
(including closure on comparable hard domains). It counts source-inclusive
nodes and checks the stated size bound.

The local run on Python 3.13.5 checked:

- six equality wrappers (t=1,...,6), 5,460 hard pairs and 21,840 full-cube
  evaluations, verifying global equivalence to z;
- 454 additional hard-domain instances, 2,921 hard pairs, both row and
  column variants, including all permitted two-bit truth-table/domain
  cases and seeded random shared NNF DAGs on a four-bit Hamming layer;
- 6,684 diagonal group assignments verifying the cover inequality.

The finite tests support the implementation; the displayed proofs supply the
general statements. No independent external mathematical review or
unrestricted circuit lower bound is asserted.
