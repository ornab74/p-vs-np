# KW transcript unfolding: exact locality, bounded-depth conversion, and a source lower-bound tradeoff

> **Later comparison:** [NATURAL_KW_CONSISTENCY_BARRIER.md](NATURAL_KW_CONSISTENCY_BARRIER.md) quantifies why the low-error reached transcript cannot be replaced by the cheap natural all-feasible-leaves condition: any negated graph-edge literal gives >3/8 natural feasible-leaf error. Exact path membership can itself require Omega(k log n) deterministic communication at a source matching-prefix gate. The bounds apply to different consistency predicates and are not interchangeable.

## Status and provenance

This note makes the deterministic Karchmer--Wigderson (KW) transcript tree of
an NNF circuit into an explicit **robust monotone circuit with local oracles**
(CLO). The construction is a direct instance of the classical KW
protocol-to-formula correspondence, augmented by promised oracles at reversed
literal leaves. It does not claim priority for KW unfolding. What matters for
this research ledger is the exact accounting: the oracle locality equals
the **reached-path** orientation defect, while the cost can be exponential
in descent depth. It does not turn a polynomial unrestricted DAG into a
polynomial CLO without an independent transcript-complexity bound.

A source-specific consequence is that, on the Krajicek--Oliveira CLIQUE hard
sets, a very shallow deterministic NNF descent cannot have arbitrarily small
reached-path defect. An additional bound uses the number of Bob/AND choices
to control positive oracle overlap. These are restricted lower bounds on a
**supplied descent representation**, not a proof that P differs from NP.

The prior [zero-defect scan barrier](ZERO_KW_DEFECT_SCAN_BARRIER.md) remains
valid: every unrestricted hard-set separator can be wrapped into a
zero-defect representation with modest **size**, but possibly large **depth**.
This note identifies the transcript cost that such a wrapper may conceal.

References:
- Karchmer and Wigderson, monotone communication/formula correspondence;
  see [Wigderson, Mathematics and Computation, chapter 15](https://www.math.ias.edu/files/Website03-25-19.pdf)
  for the classical correspondence.
- Krajicek--Oliveira,
  [On monotone circuits with local oracles and clique lower bounds](https://arxiv.org/html/1704.06241v3),
  Section 4.
- Local [source distributional theorem](SOURCE_DISTRIBUTIONAL_MONOTONE_BOUND.md)
  and the exact [reachability-DAG compiler](KW_REACHABILITY_COMPILER.md).

## 1. Deterministic transcript tree

Let U,V be **nonempty finite** subsets of the N-dimensional Boolean cube,
such that no u in U lies coordinatewise below any v in V. Let C be a
fan-in-two, negation-normal-form AND/OR **DAG** with literals x_i and
NOT x_i, and optional Boolean constants. Assume C(u)=1 for all U and
C(v)=0 for all V.

Fix the first-eligible-child rule:
- at OR, Alice chooses the first child with value one on u;
- at AND, Bob chooses the first child with value zero on v.

The current gate always has value one on Alice's input and zero on Bob's
input. This is the **1/0 invariant**. The circuit contains sharing, but its
transcript tree will deliberately unfold histories.

At a transcript node store a gate g and a nonempty product P x Q
contained in U x V, consisting of **all and only** input pairs that
generate that transcript. Initially this is (root,U,V).

- If g is OR, define P_b to be the positives in P choosing child b.
  Each nonempty descendant state is (g_b,P_b,Q).
- If g is AND, define Q_b to be the negatives in Q choosing child b.
  Each nonempty descendant state is (g_b,P,Q_b).
- A leaf is a literal. A constant can never be a reached leaf under
  the 1/0 invariant.

These splits depend only on the appropriate player's own input, so
every transcript state is a **rectangle**, including with a shared DAG.
The nonempty terminal rectangles form a disjoint partition of U x V.

Let D be the maximum number of descent moves along any reached transcript,
L the number of nonempty terminal transcripts, and R the number of those
transcripts ending at reversed literals NOT x_i. Let B be the maximum
number of **AND decisions** along any reached transcript (counting an
AND even if just one branch is nonempty). Then

    L <= 2^D,   2L-1 <= 2^(D+1)-1,   R <= L.

Write Rev_C for the set of pairs whose reached terminal is NOT x_i.
For any product distribution pi on U x V, define

    delta = pi(Rev_C).

## 2. Exact robust CLO from the transcript

**Theorem (tree unfolding).** From C and its fixed descent one can
construct an ordinary monotone AND/OR outer tree T with positive edge
literals and R independent local oracles such that:

1. T robustly separates U from V for **every** admissible monotone
   interpretation of all its oracle inputs.
2. Each oracle's promise rectangle is its reversed terminal transcript.
   Their union is **exactly** Rev_C. Locality is therefore exactly delta
   for **any** chosen hard-pair distribution pi, including the source
   uniform clique x onto-coloring product measure.
3. Counting all sources, T has at most 2L-1 <= 2^(D+1)-1 nodes,
   and R <= L <= 2^D oracle sources. Reused ordinary input leaves may
   reduce source-inclusive size further.
4. For each positive u, the number of positive oracle promises containing
   u is at most 2^B. Thus the CLO satisfies the standard overlap
   condition A_{2^B}.

**Proof.** Replace every forward terminal literal x_i by the ordinary
input x_i, and every reversed terminal NOT x_i by a fresh formal oracle
y_lambda with promise (P_lambda,Q_lambda), where P_lambda x Q_lambda
is exactly its nonempty reached transcript rectangle.

Such an oracle promise is feasible. The global no-u-below-v condition
implies that the upward closure of P_lambda is a total monotone function
which accepts P_lambda and rejects Q_lambda. Different promises can be
implemented independently.

At an OR transcript node, the child-positive sets P_b partition P while
all child-negative sides equal Q. By induction every child output is
zero throughout Q, and for each u in P some child output is one.
OR-ing the child outputs is therefore one on P and zero on Q for
**every** admissible oracle interpretation.

At an AND node, the child-negative sets Q_b partition Q while every
child-positive side equals P. Every child output is one on P; for each
v in Q at least one child output is zero. AND-ing the child outputs
preserves the local contract. Unary nodes can be compressed. Induction
at the root proves robustness.

The bad terminal rectangles are disjoint because transcript leaves
partition U x V, so their union equals Rev_C, giving exactly delta.
The resulting binary tree has L leaves and at most L-1 internal nodes.
Ordinary source sharing only decreases its source-inclusive node count.

Fix u. At each OR transcript node the route is fixed by u, while at an
AND node at most two routes remain possible as Bob's v varies. With at
most B AND decisions along a root-to-leaf path, a binary branching tree
has at most 2^B nonempty leaves for this fixed u. Only reversed leaves
are oracle promises, so u belongs to at most 2^B positive oracle sides.
This is precisely A_{2^B}. QED.

### Why this does not contradict the zero-defect wrapper

A zero-defect circuit has R=0, so the unfolded output is an ordinary
monotone formula. A polynomial-size unrestricted **DAG** need not have
few transcripts. Its unrolling may have exponentially many leaves,
as in the canonical KW formula correspondence. The scan wrapper can
be small in DAG size while demanding a long scan and many transcripts.

The earlier
[KW_REACHABILITY_COMPILER.md](KW_REACHABILITY_COMPILER.md)
gives a different bound, at most 2sW^2, using shared row/column
reachability classes. When both are available one can take the smaller
bound:

    size <= min(2sW^2, 2L-1)    [with the appropriate compiler].

The row/column compiler and transcript compiler construct different
promise families and generally have different positive overlap bounds.
No bound on W, L, D, or B follows from a small unrestricted DAG alone.

## 3. Source distributional size--depth--defect alternative

Now take the source hard sets: pure k-cliques as U and complete
(k-1)-partite graphs produced by uniform onto colorings as V, with
their product distribution. Assume the explicit parameter regime from
[SOURCE_DISTRIBUTIONAL_MONOTONE_BOUND.md](SOURCE_DISTRIBUTIONAL_MONOTONE_BOUND.md):

    n >= 2^256,  5 <= k <= n^(1/4),
    ell = floor(sqrt(k)),
    L0 = n^(ell/16).

That theorem says every ordinary monotone circuit of source-inclusive
size at most L0 has **sum of conditional errors >= 1/4**. Its
corollary for a robust CLO of that size gives R*mu >= 1/16 without
any positive-overlap assumption.

Apply the transcript construction (Theorem 2) to **any** supplied NNF
hard-set separator, regardless of its original DAG size. Its size T
is at most 2L-1 <= 2^(D+1)-1, its oracle count is at most 2^D, and
its locality is delta. There are two exhaustive possibilities:

- If T>L0, then 2^(D+1)-1 > L0.
- If T<=L0, then R*delta>=1/16, and hence
  2^D*delta >= 1/16.

Therefore the following **unconditional disjunction** holds for every
such supplied descent in the stated source parameter regime:

    BOXED: [2^(D+1)-1 > L0] OR [2^D*delta >= 1/16].      (1)

This statement does not assume the existence of a small unrestricted
circuit for full CLIQUE. It is a genuine source-domain tradeoff among
the descent depth, reached-path defect, and the known monotone lower
bound.

When delta=0, the second alternative is impossible, so

    D > log_2(L0+1)-1
      > (ell/16)*log_2(n)-1.

In particular, **any** zero-defect deterministic NNF descent that
separates these source hard sets has depth
Omega(sqrt(k)*log(n)) in the growing-k source regime. This directly
explains why the universal zero-defect scan cannot, on the source hard
sets, always be compressed to logarithmic descent depth by an
arbitrary function-preserving DAG wrapper.

For delta>0 the alternative says that a descent substantially shallower
than log_2(L0) must pay defect at least 1/(16*2^D). The bound is
conditional only on the established source distributional theorem,
not on a guessed conversion from unrestricted circuits.

## 4. Bob-branching bound and the published A_d theorem

Suppose delta<=1/16 and use the source version of the
Krajicek--Oliveira arbitrary-depth A_d lower bound. Since the
transcript CLO satisfies A_{2^B}, the source theorem gives the
corresponding lower bound on its size. A conservative asymptotic
form from the cited theorem is

    2L-1 >= n^(Omega(sqrt(k)/2^B)),                      (2)

and hence

    D+1 = Omega((sqrt(k)/2^B)*log_2(n)).

**Source-version correction:** The 2018 journal theorem statement prints
sqrt(k/d), but the displayed proof yields sqrt(k)/d, matching the
December 2019 revised arXiv v3 theorem. We use only this conservative,
proof-supported dependence with d=2^B. See
[ORACLE_SUPPORT_SPARSIFICATION_AND_EXPONENT_AUDIT.md](ORACLE_SUPPORT_SPARSIFICATION_AND_EXPONENT_AUDIT.md).
The exact universal-scan depths in
[SOURCE_BOB_BRANCHING_DEPTH_AUDIT.md](SOURCE_BOB_BRANCHING_DEPTH_AUDIT.md)
remain valid.

The Ω-constant is the one in the source theorem; no explicit numerical
constant is asserted here. In particular, if B is bounded and k grows,
a very shallow low-defect transcript is impossible. A large B can make
(2) weak. The exact theorem statement's parameter conditions
(including A_d and locality) must always be checked before applying it.

Do not mistake the A_d property of this **unfolded** circuit for
the same property of the original DAG. In the unfolded circuit,
different reversed transcripts have separate formal oracle variables
even if their terminal literal and original DAG node agree. A single
positive u can reach more than one reversed transcript as Bob varies
his negative input; A_1 is not automatic.

The finite verifier below includes an example where one positive
belongs to two reversed-leaf promises and B=1. Thus A_2 holds,
while A_1 does not.

## 5. Limits and next obligation

These theorems do not prove an unrestricted circuit lower bound.
They measure the **depth and communication transcript complexity of a
particular deterministic descent representation**, and the classical
KW correspondence provides the underlying method.

The program now has three explicitly costed robust conversions:

- row/column reachability classes, cost O(sW^2);
- transcript unfolding, cost <=2L-1<=2^(D+1)-1;
- routed arbitrary rectangle families, cost S+L_glue.

Each can preserve or bound locality under its stated hypotheses.
None automatically has polynomial size, low oracle overlap, and useful
locality for arbitrary polynomial-size unrestricted circuits.
A productive theorem would need a graph-sensitive representation
normalization controlling one of these costs **together with**
locality and overlap. Zero reached-path defect alone is a vacuous
normalization target, as shown by the scan wrapper.

## 6. Finite verification

Run:

    python tools/verify_kw_transcript_unfolding.py

The standard-library verifier constructs the **actual** transcript
tree, splits hard rectangles by the choosing player's input, and
checks exact partitioning and exact equality of the oracle rectangle
union with the reversed terminal pairs. It verifies size, depth,
number of oracles, and A_{2^B}, and checks robustness by evaluating
both extremal total monotone oracle interpretations. In addition it
checks a positive input belonging to **two** bad-leaf promises.

The local Python 3.13.5 run checked:

- 18,291 exhaustive Boolean truth-table/hard-set cases through three
  variables, with 61,535 hard-pair instances and 10,782 reversed
  terminal pairs in aggregate;
- 474 seeded random shared-DAG cases on a five-bit Hamming layer,
  with 8,989 hard-pair instances;
- explicit negative-leaf and two-overlapping-promise regressions.

All tests passed locally. They do not substitute for the general
proof or external mathematical review. Source publication CI runs
the standalone verifier alongside the preceding 39 suites.
