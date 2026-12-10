# Negative certificate profiles: a weighted sampling lower bound

> **Stronger subsequent result:** [NEGATIVE_REJECTION_SATURATION.md](NEGATIVE_REJECTION_SATURATION.md) gives a disjoint-indicator saturation bound and strengthens the half-mass negative-profile count to exponential in a small power of n for growing k and fixed polynomial size. The finite weighted sampling theorem below retains its independent hypotheses and remains valid.

## Status and hypotheses

This note uses the exact collision-locality identity in
[BIDIRECTIONAL_ORACLE_CERTIFICATES.md](BIDIRECTIONAL_ORACLE_CERTIFICATES.md)
and the finite directional approximation bound in
[SOURCE_DISTRIBUTIONAL_MONOTONE_BOUND.md](SOURCE_DISTRIBUTIONAL_MONOTONE_BOUND.md).
Its input is an **already supplied robust monotone CLO**. It does not
construct one from an unrestricted Boolean circuit.

The new result is that a polynomial-size robust source CLO of locality
at most 1/16 cannot concentrate half its negative probability on fewer
than order k log n distinct rejecting-support labels. This is a different
constraint from the existing positive minimum-support quantile. It
requires no bound on positive or negative overlap.

The directional approximation proof is the classical sunflower method,
with the underlying estimates in Krajicek--Oliveira, arXiv:1704.06241v3,
Section 4, Lemmas 5--6:
https://arxiv.org/html/1704.06241v3#S4.
We use the finite version for arbitrary ordinary monotone circuits
already derived in the repository, not the disputed journal overlap
exponent. No novelty claim for the underlying approximation method
or unrestricted complexity separation is made.

## 1. Selectors and negative cells

Let U be the pure k-cliques on n vertices with the uniform measure P,
and V the complete exactly-(k-1)-partite graphs with the uniform measure Q.
Equivalently the negative sample is induced by a uniform onto coloring
with q=k-1 labeled colors. The two hard sides are separately antichains.

Let D(x,y_1,...,y_R) be a supplied robust monotone CLO with size s
counting all nodes. Its promises are U_j x V_j; its locality is mu.
Choose any deterministic accepting selector K(u) and rejecting
selector Z(v) satisfying

    K(u) subseteq {j:u in U_j},      D(u,1_K(u))=1,
    Z(v) subseteq {j:v in V_j},      D(v,1_[R]\Z(v))=0.

These exist by the extremal characterization on the source antichains.
The notation 1_[R]\T denotes the bit vector equal to one outside T and
zero inside T, not a total admissible oracle interpretation.

For every realized negative support label T define

    V_T={v:Z(v)=T},       q_T=Q(V_T),
    G_T(x)=D(x,1_[R]\T).

Keep only positive-probability cells. These cells partition the negative
measure and sum to one. The ordinary monotone guard G_T rejects the
entire cell V_T, and accepts every positive u with K(u) intersect T empty:
the latter follows since 1_K(u) <= 1_[R]\T coordinatewise.

For each positive u put

    delta(u)=Q({v:K(u) intersect Z(v) !=empty})
            =sum_{T:T intersects K(u)} q_T,
    nu=E_{u~P} delta(u)<=mu.

The last inequality is the two-sided promise-sparsification theorem.
If mu<=1/16, Markov's inequality gives

    P({u:delta(u)<=1/8}) >= 1/2.                     (1)

## 2. A finite negative-profile concentration theorem

Fix an integer h>=1 and a size bound S=h(s+1). Suppose a directional
approximation theorem on the hard measure says that every ordinary
monotone circuit C of size at most S satisfies

    P(C=1)<=A   OR   Q(C=1)>=1-theta,

where

    0<theta<=1/8,          A<2^(-(h+1)).             (2)

For source CLIQUE one may use exactly A=S*M^2*a and theta=1-eta+B,
where B=S*M^2*r^p/rho and the quantities M,a,r,p,rho,eta are defined in
the source distributional note. The source theorem is a strict
directional dichotomy, so a guard rejecting strictly more than theta
of the negatives must accept at most A of the positives.

**Theorem.** Under (1)-(2), every collection of m distinct negative
support labels whose cells carry total probability at least 1/2
satisfies

    BOXED: m >= ceil(h/(8*theta)).                   (3)

This holds for every pair of deterministic accepting and rejecting
selectors, including minimum-cardinality choices. No efficient
selector search is asserted.

**Proof.** Suppose instead that a collection L of m labels has mass
at least 1/2 and 8*m*theta<h. Discard its labels of weight less than
1/(8m). The surviving collection has total mass at least 3/8.

Sample labels from that surviving collection without replacement,
with each remaining label chosen proportionally to q_T. Stop at the
first time that the sum of the selected label masses exceeds theta.
This sampling law depends on the negative weights, not on the sampled
positive input. It always stops: before stopping, the remaining mass
is at least 3/8-theta>=1/4. Every selected label has weight at least
1/(8m), so the number of selected labels is at most

    r=floor(8*m*theta)+1 <= h.

For any sampled sequence T_1,...,T_j, construct

    C(x)=AND_{i=1}^j G_{T_i}(x).

Copying guards and adding j-1 binary AND gates costs at most
j(s+1)-1<=S nodes. This circuit rejects the union of the selected
negative cells, whose probability is strictly greater than theta.
Every outcome of the sampling therefore gives P(C=1)<=A.

Now fix a positive u with delta(u)<=1/8. Before any selection, conditional
on the past, the remaining negative mass is at least 1/4, and the
remaining mass of labels intersecting K(u) is at most delta(u)<=1/8.
The conditional probability that the next sampled label is disjoint
from K(u) is at least 1/2. Once the process has stopped, regard further
steps up to h as automatic successes; they select no additional labels.
The chain rule shows that the probability all selected labels are
disjoint from K(u) is at least 2^(-h).

Whenever that happens C(u)=1, by the monotonicity observation of
Section 1. Average first over the sampling and then over positives.
Using (1),

    E_sample P(C=1) >= (1/2)*2^(-h)=2^(-(h+1))>A,

contradicting the pointwise upper bound P(C=1)<=A for every sample.
Thus 8*m*theta>=h. Since m is integral, (3) follows. QED.

The stopping rule is essential to this argument: each sampled circuit
must reject a sufficient amount of negative mass, not merely do so in
expectation. Sampling with replacement would also need an additional
distinct-label coverage argument.

## 3. Explicit polynomial-size source regime

Here is a fully stated growing-k consequence using only the previously
proved finite directional estimates. Let a>=0 be a fixed real constant,
and assume

    n>=2^256,   5<=k<=n^(1/4),   s<=n^a,   mu<=1/16.

Choose the integer parameters

    ell=ceil(8*(a+4)),     h=floor(log_2 n),
    p=ceil(10*sqrt(k)*log_2 n),

and additionally require k>=16*ell^2. This last condition holds
eventually in any growing-k source family at fixed a.

Put S=h(s+1)<=n^(a+2). From Section 4 of the source distributional note,
the same elementary bounds on M and a_trunc hold whenever ell<=sqrt(k):

    M=(p-1)^ell ell! <= n^(5*ell/16),
    a_trunc=binom(n-ell-1,k-ell-1)/binom(n,k)
            <=n^(-3*(ell+1)/4).

Consequently the finite positive directional error satisfies

    A=S*M^2*a_trunc
     <= n^(a+5/4-ell/8)
     <= n^(-11/4)
      < 2^(-(h+1)).

The final strict inequality follows since h<=log_2(n) and n>=2^256.
The onto probability rho is at least 3/4, and
r=binom(ell,2)/(k-1)<1/2. Hence

    B=S*M^2*r^p/rho
     <= (4/3)*n^(a+2+5*ell/8-10*sqrt(k))
     <= (4/3)*n^(-2)
     <= 1/k.

For the middle inequality use sqrt(k)>=ell and
a+2<=ell/8-2; this gives exponent at most -37*ell/4-2.
The last inequality holds in the stated range.

The probability eta that a fixed ell-set is rainbow under onto
coloring satisfies 1-eta<=r/rho. Thus

    0 < theta=1-eta+B
       <= (4/3)*ell*(ell-1)/(2*(k-1)) + 1/k
       <= (ell^2+1)/k <= 2*ell^2/k <= 1/8.

The inequality 1-eta>0 follows from ell>=2 and the existence of onto
colorings identifying a fixed pair (n>=k). All assumptions of the
finite theorem hold. Combining (3) with theta<=2ell^2/k gives

    BOXED: any collection carrying at least half the negative mass
           has at least k*floor(log_2 n)/(16*ell^2)
           distinct rejecting-support labels.                 (4)

In particular the number needed is Omega_a(k log n) for fixed a and
growing k. This is a lower bound on concentration of the label
distribution, not just on the number of realized labels with
arbitrarily small weight.

### Consequences for negative support load and entropy

Prune unused oracle inputs so R<=s. If a collection of negative inputs
of mass at least 1/2 has selected support size at most d, all their
labels occur among at most

    sum_{j=0}^{min(d,R)} binom(R,j)

subsets. That quantity must therefore be at least the lower bound
in (4). For d=1 this gives

    R+1 >= k*floor(log_2 n)/(16*ell^2).

This rules out a particular regime of small oracle count with
predominantly singleton rejecting certificates, not every
polynomial-size CLO.

For the finite theorem let M0=ceil(h/(8theta))>1. Labels of weight
strictly greater than 1/(M0-1) number at most M0-2, so by (3) they
carry less than half the negative mass. The remaining mass is greater
than 1/2 and every corresponding label has probability at most
1/(M0-1). The base-two Shannon entropy therefore satisfies

    H(Z) >= (1/2)*log_2(M0-1).

This complements the earlier stronger-in-k positive-label entropy
bound; no symmetry of the two source distributions is presumed.

## 4. Verification and limitations

Run tools/verify_negative_profiles_and_edge_floor.py. The first
section builds explicit robust monotone DAGs on separate one-hot hard
sides, verifies their extremal oracle evaluations, constructs the actual
constant-fixed negative guards, and enumerates the exact rational
law of the stopped sampling. It checks the per-positive success
probability, negative rejection of every sampled guard conjunction,
and expected positive acceptance. The one-hot fixtures test the
sampling lemma, not the asymptotic CLIQUE premise.

The standalone local run checked 1,004 such circuit/collection/threshold
cases, 702,112 stopped sampling transcripts (696,596 multi-step),
758 positive-locality cases and 94 partial-collection fixtures.
The general sampling and parameter proofs above establish (3)-(4);
finite checks do not prove the directional approximation theorem.

The result is a necessary condition on a supplied robust source CLO.
It does not bound negative supports of arbitrary unrestricted circuits,
and the full-function CLIQUE-to-useful-CLO conversion remains open.
No independent external mathematical review or P-vs-NP solution is claimed.
