# Deterministic KW reached-path defect can always be made zero

> **Later depth-sensitive counterpart:** [KW_TRANSCRIPT_UNFOLDING.md](KW_TRANSCRIPT_UNFOLDING.md) unfolds the deterministic KW transcript tree (rather than shared reach neighborhoods), giving an exact-locality robust CLO of size <=2^(D+1)-1 and A_{2^B}. This supplies a source depth--defect tradeoff, but the size may be exponential in D; the zero-defect scan barrier still refutes generic polynomial compression.

## Result and scope

This note refutes a central candidate invariant of the audit program.
For any NNF circuit separating monotonically separable hard sets, a
function-preserving wrapper adds at most three nodes per input coordinate
and makes the actual deterministic Karchmer--Wigderson (KW) descent
produce a valid monotone witness on every hard pair.

This is stronger than the earlier programmed-slice or diagonal-cover
counterexamples. Even minimizing reached-path defect over equivalent
representations with a modest size allowance cannot distinguish easy
monotone circuits from functions with large monotone circuit complexity.

A generic polynomial-size conversion from such zero-defect representations
to robust CLOs of comparable locality is false, including on the original
source CLIQUE hard sets if the input circuit is only required to separate
those sets. The separate conjecture restricted to circuits computing the
full CLIQUE function is not refuted by the hard-set separator example,
and the unrestricted separation remains unproved.

## 1. Universal scan wrapper

Let C be any NNF AND/OR DAG with positive and negative literal sources
on N input coordinates. Constants are allowed. Let U,V be nonempty
finite hard sides with C(U)=1, C(V)=0, and no u in U, v in V satisfying
u<=v coordinatewise. Fix any permutation i_1,...,i_N of the coordinates.

Let F_{N+1}=C and, working backwards, define

~~~
F_j = (x_{i_j} AND F_{j+1}) OR F_{j+1}.
~~~

The continuation F_{j+1} is shared between the two uses. At each AND,
the literal is the first child; at each OR, the AND is the first child.
All descent choices use the first eligible child.

**Theorem.** The wrapper F_1 computes exactly C on the whole cube. If
C has s source-inclusive nodes, the wrapped DAG has at most s+3N
nodes, or s+2N when all positive literal sources are already available.
On every hard pair, the actual deterministic KW descent terminates
at the first coordinate in the chosen order with u_i=1 and v_i=0.
In particular its reversed-pair set is empty, for every pair measure.

**Proof.** Absorption gives F_j=F_{j+1} on all inputs; induction gives
F_1=C. At a stage reached by a hard pair, the continuation has value
1 on u and 0 on v. If u_i=0, Alice must choose the second child,
F_{j+1}. If u_i=1, Alice chooses the first child, the AND.
At that AND, if v_i=0 Bob chooses the first child x_i and terminates
at a valid monotone witness; if v_i=1 Bob must choose F_{j+1}.
Thus the descent advances to the next stage exactly when this
coordinate is not a monotone witness. Monotone separability guarantees
at least one such coordinate, so the original circuit is never entered.
Two binary gates per coordinate and at most N new literal sources
suffice. QED.

The construction uses fixed local first-eligible choices, not an
adaptive tie-breaking strategy depending jointly on both inputs. It
does not claim small formula size: unfolding the shared continuations
can be exponential. It also adds up to 2N to depth and does not
preserve bounded-depth hypotheses.

### Consequence for function-level minimization

For any monotonically separable pair U,V and any NNF circuit of size s
computing a function with the required hard-side values,

~~~
defect_nu(C_wrapped)=0,
defect_nu(f,s+3N)=0
~~~

for every probability distribution nu on U x V, where the second
quantity minimizes over circuits computing the same whole-cube function.
An equivalent general Boolean circuit can first be converted to NNF by
the usual paired De Morgan rails with linear overhead. In particular
the proposed low-defect normalization of a small unrestricted circuit
for CLIQUE is automatic. It cannot by itself be the missing proof step.

## 2. Zero locality means exact ordinary monotone separation

For a finite hard pair with a full-support product measure, zero union
locality of a robust CLO implies each promise rectangle has an empty
side. A constant zero is admissible when the positive side is empty;
a constant one is admissible when the negative side is empty. Choose
one such constant independently for every rectangle.

Robust correctness then gives an ordinary monotone separator of no
greater source-inclusive size. This argument requires neither an
antichain assumption nor a positive-overlap bound.

Consequently any generic compiler that maps a supplied small NNF
with zero reached-path defect to a polynomial-size robust CLO of
locality zero would give polynomial ordinary monotone compression.
More generally, a promise of locality at most c*defect, for any
finite multiplicative factor c, also forces locality zero here.

### Whole-function counterexample using established lower bounds

This implication is already false for full monotonically increasing
Boolean functions computable by polynomial-size unrestricted circuits.
For example, bipartite perfect matching is monotone and polynomial-time
computable but requires superpolynomial ordinary monotone circuit size
(Razborov 1985). Cavalar, Goos, Riazanov, Sofronova and Sokolov,
[Monotone Circuit Complexity of Matching](https://arxiv.org/abs/2507.16105)
(STOC 2026), strengthen that lower bound to exponential size.

Use U=f^{-1}(1), V=f^{-1}(0) and the uniform distributions on the two
sides, then apply the scan wrapper to a polynomial-size circuit for f.
This gives a polynomial-size representation computing f everywhere
with defect zero. Any polynomial-size robust zero-locality CLO for
these sides would compute f exactly as an ordinary monotone circuit,
contradicting the established lower bound.

This does not assume or prove P!=NP. It only uses a known
monotone-versus-general size separation.

## 3. Counterexample on the actual source CLIQUE hard sets

There is also a direct counterexample to the hard-set-only version of
the conversion, without changing the source distribution or relying on
matching. Let the source positive graphs be pure k-cliques on n
vertices and the source negatives be complete (k-1)-partite graphs
with exactly k-1 nonempty parts. Write

~~~
N = binom(n,2),
c = binom(k,2).
~~~

Assume k>=3 and n-1>c, as holds in the growing source regime
5<=k<=n^(1/4) and n>=2^256.

Every pure positive clique has exactly c edges. Every negative
complete multipartite graph has at least n-1 edges: choose any
nonempty proper part of size a, which supplies a(n-a)>=n-1 crossing
edges. Thus the unrestricted density separator

~~~
C_density(x) = 1[sum_i x_i <= c]
~~~

accepts every source positive and rejects every source negative.

It has a polynomial-size NNF circuit. Build the threshold for at least
c+1 ones with states T(i,j), the assertion that the first i bits
contain at least j ones:

~~~
T(i,j)=T(i-1,j) OR (x_i AND T(i-1,j-1)),
T(i,0)=1, T(0,j)=0 for j>0.
~~~

Use j=1,...,c+1 and complement the output by De Morgan, replacing
input signs and constant values while exchanging AND/OR. This gives
an NNF of size at most N+2+2N(c+1).
The scan wrapper gives size at most 2N(c+1)+4N+2 and zero reached-path
defect on the entire source hard product.

In the explicit source regime of
[SOURCE_DISTRIBUTIONAL_MONOTONE_BOUND.md](SOURCE_DISTRIBUTIONAL_MONOTONE_BOUND.md),
every ordinary monotone circuit with size at most
L_0=n^(floor(sqrt(k))/16) has total conditional error at least 1/4.
For growing k, L_0 eventually exceeds every fixed polynomial in n.
Thus no polynomial-size exact ordinary monotone separator exists
on these hard sides. By Section 2, no polynomial-size robust CLO
of zero locality exists either.

The contradiction is on the same uniform pure-clique and onto-coloring
hard measures. It directly refutes the generic hard-set-only claim
"small circuit plus small reached-path defect implies small robust CLO
of comparable locality", even allowing a completely redesigned outer
circuit rather than requiring it to preserve the original reach
relations.

Important distinction: C_density does **not** compute the full CLIQUE
function. For example the empty graph is accepted by C_density and
has no k-clique. The above argument does not disprove a theorem whose
premise specifically requires a polynomial-size circuit computing
CLIQUE on every graph. Such a theorem at zero locality would already
give the ordinary monotone compression sought by the program; the
zero-defect condition adds no restriction beyond the linear wrapper.

The same source hard-set counterexample works with the nonconstant
coloring negative domain and its full-support measure, since the
density argument includes every nonconstant complete multipartite graph
and the onto subset remains hard.

## 4. Quantitative obstruction for the exact reachability compiler

The previous [reachability-class compiler](KW_REACHABILITY_COMPILER.md)
has size at most 2sW^2 for either its row or column neighborhood
width W. On the density scan wrapper the reversed-pair set is empty,
so the compiler produces an ordinary monotone separator without any
oracle. By the source theorem it must have size greater than L_0.
Therefore for both W_row and W_col,

~~~
W > sqrt(L_0/(2s)).
~~~

This forces superpolynomial width for the polynomial-size density
scan family in the growing source regime. It is a source-domain
lower bound on this reachability complexity, not merely a generic
tagged example. It follows from the proved compiler and distributional
lower bound, not from a claim that all small circuits for CLIQUE have
large width.

## 5. Revised research direction

Reached-path defect alone is now ruled out as an informative invariant,
even at zero. The old function-level minimum cannot repair it. The
useful question is whether one can obtain a **joint** restriction on
size and reachability width, or a cheap consistency-set membership
condition with every feasible bad leaf controlled. The scan wrapper
has small size but very large reachability width on the source domain.

The general protocol-to-CLO framework requires more than the correctness
of a single reached path; see [Krajicek's protocol/CLO paper](https://arxiv.org/abs/1611.08680)
and the earlier [hybrid protocol contract](HYBRID_CLO_PROTOCOL_CONTRACT.md).
The explicit conditional reachability compiler supplies a valid alternative
when width is bounded. Neither approach establishes that bound from
an unrestricted small circuit. A different source-specific structural
invariant, not invariant merely under output-preserving wrapping, is needed.

## 6. Finite verification

Run python tools/verify_zero_defect_scan.py. It constructs actual shared
NNF DAGs and checks the selected terminal is exactly the first correctly
oriented coordinate. The completed local run covers:

- all 276 Boolean functions on widths one, two, and three; both increasing
  and decreasing scan orders; 4,240 whole-cube output evaluations and
  4,794 oriented hard-pair checks (for arbitrary functions only pairs
  with a correctly oriented witness are counted);
- four explicit source CLIQUE domains, including 70,595 hard pairs;
  all have zero reversed terminals;
- 1,024 whole-cube threshold output checks at n=5, and two actual
  zero-oracle row/column compiler outputs on that domain.

The threshold DP is complemented in NNF, and all finite source negatives
are enumerated via surjective colorings with deduplication by graph.
Finite source tests use smaller parameters to exercise the construction;
the superpolynomial conclusion uses the written source-regime theorem.
The local script imports the reachability checker from the preceding
commit. No independent external mathematical review is claimed.
