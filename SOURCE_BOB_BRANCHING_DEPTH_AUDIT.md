# Sharp A_d overlap exponent and exact Bob-side cost of zero-defect scans

## Scope and external theorem audit

This note audits the strength of the **published** Krajíček--Oliveira
monotone-CLO lower bound and derives a sharper consequence for the
transcript-unfolding construction in
[KW_TRANSCRIPT_UNFOLDING.md](KW_TRANSCRIPT_UNFOLDING.md).
It also gives an exact combinatorial evaluation of the worst-case KW
depth and Bob-decision count for a full edge-coordinate scan on the
source CLIQUE hard sets, independently of its edge ordering.

The published exponent is **sqrt(k/d)**, not sqrt(k)/d.
The latter is a weaker valid consequence for d>=1, but it unnecessarily
loses a square root when applied to d=2^B. The original theorem is in
Krajíček--Oliveira, *On monotone circuits with local oracles and clique
lower bounds*, CJTCS 2018, Theorem 1.2(1):
https://cjtcs.cs.uchicago.edu/articles/2018/1/contents.html
and the published text:
https://www.karlin.mff.cuni.cz/~krajicek/monotone.pdf

**Published input theorem.** For sufficiently large n, in the range

    5 <= k <= n^(1/4),

a robust monotone CLO on pure k-cliques versus exactly-(k-1)-partite
negative graphs, with union locality mu<=1/16 and positive-side overlap
condition A_d, has size

    size >= n^(c sqrt(k/d))                                    (1)

for an asymptotic positive constant c from the published lower bound.
No explicit numerical value for c is assumed in this note. The theorem
is a result about **monotone circuits with restricted local oracles**,
not unrestricted Boolean circuits.

## 1. The sharpened KW transcript theorem

Let C be a supplied NNF AND/OR DAG separating the source hard sets.
Fix a first-eligible deterministic KW descent. Write:

- D = maximum number of descent moves on a reached hard pair;
- B = maximum number of Bob/AND choices on a reached hard pair;
- delta = probability of reversed terminal literals under the source
  uniform-clique x onto-coloring product distribution.

The exact transcript compiler of
[KW_TRANSCRIPT_UNFOLDING.md](KW_TRANSCRIPT_UNFOLDING.md)
constructs a robust CLO with:

    size T <= 2^(D+1)-1,
    locality mu = delta,
    positive oracle overlap at most d = 2^B.

Consequently, when delta<=1/16, Theorem (1) gives

    2^(D+1)-1 >= n^(c sqrt(k/2^B)),

and hence the **stronger** asymptotic depth--Bob branching bound

    BOXED: D+1 >= c sqrt(k/2^B) log_2(n).                     (2)

The prior local presentation had the weaker exponent
sqrt(k)/2^B; (2) uses the published sqrt(k/d) dependence and
improves that by a factor 2^(B/2) when B>0.

In particular, if a family of descents has maximum depth

    D <= C log_2(n)

for a fixed constant C>0, then for n>=2,

    (C+1) log_2(n) >= D+1
                        >= c sqrt(k/2^B) log_2(n).

Solving for B gives

    BOXED: B >= log_2(k) - 2 log_2((C+1)/c).                  (3)

Thus in any growing-k source family of **logarithmic-depth,
low-defect** deterministic NNF descents, Bob must make at least
log_2(k)-O_C(1) AND choices on some reached path. A proof with
B=o(log k) and D=O(log n) would contradict the published
monotone-CLO lower bound, provided its locality is <=1/16.
The constant in O_C(1) depends on the theorem's asymptotic c
and on the selected depth constant C.

Formula (2) does not assume that the original DAG is small.
It applies to a **specific supplied descent** after unfolding,
and is not an unrestricted size lower bound.

If delta=0, the unfolded construction has **no oracle sources**,
so the stronger promise A_1 holds vacuously. The source ordinary
monotone lower bound then already forces

    D+1 = Omega(sqrt(k) log n),

regardless of B. This zero-defect conclusion was previously
established through the explicit distributional bound; (2)
is most informative for small **positive** delta when an
oracle overlap parameter is actually needed.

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
for n=50,k=8 and n=200,k=20, plus the correct dependence of
sqrt(k/d) on d=2^B.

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
The sharper exponent in (2) is a necessary condition for
particular low-defect, low-depth representations, and the
scan theorem measures one reason why size-only normalization
cannot satisfy it. Either a new source-specific compression
theorem or an alternative unrestricted circuit lower bound
is required.
