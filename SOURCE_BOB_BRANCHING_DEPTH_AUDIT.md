# Corrected A_d source exponent and exact Bob-side scan costs

> **Correction to the December 9 checkpoint:** The previously asserted
> `n^{Omega(sqrt(k/d))}` and its `B>=log_2(k)-O(1)` consequence are
> **withdrawn as proof-supported claims**. The 2018 journal statement
> displays that exponent, but its displayed proof supports
> `n^{Omega(sqrt(k)/d)}`, which is also the theorem's form in the
> December 2019 revised arXiv version. See
> [ORACLE_SUPPORT_SPARSIFICATION_AND_EXPONENT_AUDIT.md](ORACLE_SUPPORT_SPARSIFICATION_AND_EXPONENT_AUDIT.md).
> The **exact scan-depth and Bob-decision theorem in Section 2 is
> unaffected**.

## Scope and primary-source discrepancy

The source monotone-CLO lower bound is Theorem 1.2(1) of
Krajíček--Oliveira (Chicago Journal of Theoretical Computer Science,
2018). Its printed journal statement has the stronger d-dependence
`sqrt(k/d)`. However, the displayed proof on page 15 bounds
`(s+1)^(d+1)>=n^{Omega(sqrt(k))}` and explicitly uses
`s>=n^{Omega(sqrt(k)/d)}`. The later revised preprint, arXiv
1704.06241v3 (December 2019), Theorem 2(1), states the latter.
The stronger printed claim has not been independently verified here.

- Journal, Theorem 1.2(1) p.4 and proof p.15:
  https://www.dcs.warwick.ac.uk/~igorcarb/documents/papers/KO18.pdf
- Revised version, Theorem 2(1) and Section 4:
  https://arxiv.org/html/1704.06241v3

We use the conservative, proof-supported source lower bound for
robust CLIQUE CLOs with locality <=1/16 and A_d, in the range
5<=k<=n^(1/4):

    size >= n^(c sqrt(k)/d),                              (1)

with a positive unspecified source-theorem constant c and
sufficiently large source parameters. No explicit numeric c
is claimed. The mathematical theorem may be stronger than its
displayed proof, but the prior upgrade was not justified by
that proof.

In the last sentence of source Section 4 the expression e^d*s
uses **e for the number of oracle inputs**, not Euler's
constant. It must not be misread as exp(d)*s.

## 1. Supported KW transcript consequence

Let D be maximum reached descent depth, B maximum number of
Bob/AND choices on a reached path, and delta reached-path
orientation defect on the source pure-clique × onto-coloring
product measure. The exact KW transcript compiler builds a
robust monotone CLO with at most 2^(D+1)-1 nodes, locality
delta, and overlap at most d=2^B.

If delta<=1/16, (1) implies

    2^(D+1)-1 >= n^(c sqrt(k)/2^B),

and therefore

    BOXED: D+1 >= c (sqrt(k)/2^B) log_2(n).             (2)

For D<=C log_2(n), this gives

    BOXED: B >= (1/2) log_2(k)-log_2((C+1)/c).          (3)

Thus logarithmic-depth, low-defect deterministic source NNF
descents still require Omega(log k) Bob choices, but the
coefficient 1 in the previous `log_2(k)-O(1)` statement
is **not** justified by the source proof. No unrestricted
circuit lower bound follows.

If delta=0, the converted formula has zero oracle sources,
so the stronger ordinary-monotone argument separately gives
D=Omega(sqrt(k) log n). This conclusion is unchanged by the
d-dependence correction.

## 2. Exact depth and Bob decisions of the universal scan

Let N=binom(n,2), q=k-1, and n>=k>=3.
Take the source positive pure K_k graphs and negative complete
q-partite graphs using exactly q nonempty parts. Fix **any**
permutation e_1,...,e_N of the N graph-edge coordinates and
any NNF circuit C separating the source hard pair.

The universal zero-defect wrapper from
[ZERO_KW_DEFECT_SCAN_BARRIER.md](ZERO_KW_DEFECT_SCAN_BARRIER.md)
is defined backwards from F_{N+1}=C by

    F_i = (x_(e_i) AND F_(i+1)) OR F_(i+1).

The AND child comes first at each OR. The edge literal comes first
at the AND, and all child choices use first-eligible descent.

**Exact scan theorem.** Counting each traversed OR or AND edge as
one KW move, and each traversed AND as one Bob decision, the
maximum counts over source hard pairs satisfy

    BOXED: D_max = N + binom(k,2);
           B_max = binom(k,2).                                (4)

This equality holds for **every fixed ordering** of the graph edges.

**Proof of upper bounds.** On a pure positive K_k, exactly
c_k=binom(k,2) graph-edge inputs have value one. At each scanned
coordinate Alice makes one OR move. If the positive edge bit is
zero, Alice immediately proceeds to the next continuation, using
no AND gate. If it is one, Alice enters the AND and Bob makes one
additional move, either terminating at a valid monotone witness
when the negative edge is absent or continuing when it is present.
As the source pair is monotonically separable, some witness is
always found before the base C can be reached. There are at most
N OR moves and c_k AND moves, so D<=N+c_k, B<=c_k.

**Proof of equality.** Let e_N={a,b} be the globally last scanned
graph edge. Choose any k-element clique vertex set K containing
a and b. Color a and b with color zero and give the other k-2
vertices distinct colors 1,...,k-2. Assign all outside vertices
any of these k-1 colors. The resulting coloring is surjective
onto q=k-1 colors. Its complete multipartite negative graph v
has **every** edge inside K except e_N: among clique vertices,
the only equal-colored pair is (a,b). Let u be the pure clique
on K.

For every earlier scanned coordinate, either u_e=0 or u_e=v_e=1.
Therefore the descent continues at every earlier coordinate.
At the final coordinate, u_(e_N)=1 and v_(e_N)=0, so the descent
terminates at x_(e_N). Along this path all N OR gates and all
c_k AND gates associated with positive clique edges are visited.
Thus D=N+c_k and B=c_k. This constructs a worst-case pair for
every fixed edge order, proving (4). QED.

For example, n=8,k=4 gives N=28,c_k=6,D_max=34,B_max=6.
For n=200,k=20 this becomes N=19,900,c_k=190,D_max=20,090,
although the wrapper only adds O(N) shared DAG nodes.

This calculation also explains why the source A_d theorem does
not turn the universal scan into a small-CLO contradiction:
the scan has worst-case depth Theta(n^2) and Bob branching
Theta(k^2). The unfolding upper bound can be exponential in
both quantities. At **zero** defect the oracle set is empty
and A_1 applies, but the transcript tree remains huge.

The result is for a **fixed edge order independent of (u,v)**.
It does not rule out adaptive graph-specific protocols or
a different representation that compresses its transcript tree.

## 3. Verified finite instances

The dependency-free verifier

    python tools/verify_source_bob_depth.py

independently enumerates source hard pairs and simulates the
actual OR/AND decision sequence. It checks all 720 edge orders
for n=4,k=3 and eight orders each for six additional source
domains through n=8,k=4. For every tested order it constructs
the explicit last-edge collision coloring and checks that the
maxima achieve (4). It also tests large constructed witnesses
for n=50,k=8 and n=200,k=20, plus a finite arithmetic comparison of the distinct expressions
sqrt(k/d) and sqrt(k)/d. The latter is the conservative
source-proof dependence. Arithmetic comparisons alone do not
validate either asymptotic lower bound.

The completed local run checked 768 edge orders, 680,000 hard
pair descents, 400 larger constructed worst cases, and
120 finite exponent comparisons. Compilation and all checks
passed. These finite tests do not prove the asymptotic
theorem; the proofs above provide the general argument.
No new unrestricted P-vs-NP proof or independent external
mathematical review is claimed.

## 4. Remaining obligation

The missing P-vs-NP step is still a structural implication
from a polynomial-size **full CLIQUE function** circuit to a
polynomial-size robust source CLO with simultaneously suitable
locality and positive overlap. An exact transcript compiler
with exponential transcript size does not establish it.
The proof-supported weaker bound in (2) still constrains
particular low-defect, low-depth representations, while the
scan theorem measures why size-only normalization cannot
control their transcript complexity. Either a new source-specific compression
theorem or an alternative unrestricted circuit lower bound
is required.
