# Negative rejection saturation and negative-overlap lower bounds

> **Further structural consequences and limitation:** [ORACLE_FRONTIER_ABSTRACTION.md](ORACLE_FRONTIER_ABSTRACTION.md) transfers the negative label bound to complete oracle-to-output frontiers and mixed gate counts. [JOINT_CERTIFICATE_CONSTRAINTS_BARRIER.md](JOINT_CERTIFICATE_CONSTRAINTS_BARRIER.md) shows that the positive/negative abstract cut and mass inequalities can hold simultaneously for polynomial oracle universes on the exact source domains. Its robust realization does not have a polynomial-size bound. Gate structure is still needed.

## Scope and provenance

This note strengthens the negative-profile sampling bound without any
new assumption about unrestricted circuits. It starts with the finite
directional approximation theorem proved in
[SOURCE_DISTRIBUTIONAL_MONOTONE_BOUND.md](SOURCE_DISTRIBUTIONAL_MONOTONE_BOUND.md),
which uses the classical sunflower method and Krajicek--Oliveira,
arXiv:1704.06241v3, Section 4, Lemmas 5--6
(https://arxiv.org/html/1704.06241v3#S4). We retain its exact source
measures and directional errors. The additional argument uses a maximal
vertex-disjoint family of approximating clique indicators and permits
a larger sunflower parameter. No priority claim about the underlying
approximation method or this consequence in the wider literature is
made.

The resulting ordinary-monotone saturation theorem implies an
exponentially small upper bound on the mass of most rejecting-support
cells of a supplied robust CLO. The theorem does not derive a CLO
from an unrestricted circuit, and no P versus NP separation is claimed.

## 1. Source distributions and a finite saturation theorem

Let 3<=k<n, q=k-1, U be uniformly sampled pure k-cliques K_B on
[n], and V be uniformly sampled complete exactly-q-partite graphs,
equivalently the graphs of uniformly sampled onto q-colorings.
Write P and Q for the two probability measures and rho for the
probability that an unconditioned uniform q-coloring is onto.

Let C be an ordinary monotone AND/OR circuit of source-inclusive
size s. Fix integers 2<=ell<=k-1 and p>=2, and write

    M=(p-1)^ell * ell!,
    a=binom(n-ell-1,k-ell-1)/binom(n,k),
    r=binom(ell,2)/q,
    A=s*M^2*a,
    B=s*M^2*r^p/rho.

The finite directional theorem constructs a DNF F of at most M
clique indicators of vertex-set size at most ell, with constant
indicators allowed, satisfying

    P(C=1,F=0)<=A,
    Q(C=0,F=1)<=B.

Here B is the negative-direction approximation error, not a vertex set.

**Theorem 1 (finite saturation).** If P(C=1)>=gamma>A and 0<gamma<=1,
then, with

    m0=ceil((gamma-A)*n/(ell*k)),

we have

    BOXED: Q(C=0)<=min(1, B+min(1,r)^m0/rho).          (1)

This formula also holds if the approximator is identically one;
in that case the sharper upper bound B suffices.

**Proof.** The directional positive estimate gives P(F=1)>=gamma-A>0,
so F is not identically zero. If F has a constant-one indicator,
Q(C=0)<=B immediately. Otherwise every term is an indicator of a
clique on at least two and at most ell vertices.

Choose any maximal pairwise vertex-disjoint subfamily S_1,...,S_m
of these terms, and let L be their vertex union. Maximality implies
that every term intersects L; also |L|<=ell*m. A pure k-clique K_D
can satisfy a nonconstant indicator S only if S is contained in D.
Therefore F(K_D)=1 implies that D intersects L. By the union bound,

    gamma-A <= P(F=1) <= Pr[D intersects L]
                         <= k*|L|/n <= k*ell*m/n.

Thus m>=m0.

In an unconditioned uniform q-coloring, failure of the S_i indicator
means that at least two vertices of S_i get the same color. This
has probability at most min(1,binom(|S_i|,2)/q)<=min(1,r).
The m failures are independent because the S_i are vertex-disjoint.
Rejection by F implies all m chosen indicators fail, so

    Pr_unconditioned(F=0)<=min(1,r)^m.

Conditioning on an onto coloring increases this bound by at most
1/rho. Finally, Q(C=0) <= Q(F=0)+Q(C=0,F=1). Combining these gives
(1). No independence after conditioning is assumed. QED.

The earlier nonzero-approximator dichotomy needed only one
indicator. The additional positive acceptance threshold in (1)
forces many disjoint indicators and hence gives a substantially
stronger negative rejection estimate.

## 2. Explicit source-size range

Assume

    n>=2^256,   5<=k<=n^(1/4),
    ell=floor(sqrt(k)),   s<=n^(ell/16).

Set gamma=n^(-1/4) and p=ceil(n^(3/16)). These choices are
permitted by the arbitrary-p finite directional theorem.
Since ell<=n^(1/8) and ell!<=ell^ell,

    M<=n^(5*ell/16),
    a<=(k/n)^(ell+1)<=n^(-3*(ell+1)/4),
    A<=n^(-ell/16-3/4)<gamma/2.

The prior onto estimate gives rho>=3/4 and
r=ell*(ell-1)/(2*(k-1))<1/2. Thus

    B <= (4/3)*n^(11*ell/16)*2^(-n^(3/16))
      <= (4/3)*2^(-n^(3/16)/2).

For the last step, write u=log_2(n)>=256. The inequality
2^(u/16)>=(11/8)*u holds at u=256 and the ratio of
the left side to u increases thereafter. Consequently
(11*ell/16)*u<=n^(3/16)/2.

The disjoint-family lower bound satisfies

    m0 >= gamma*n/(2*ell*k)
       >= n^(3/8)/2 >= n^(3/16).

Substitution in (1), and the fact that
(8/3)*2^(-x/2)<=2^(-x/4) for x>=4*log_2(8/3),
gives the fully explicit implication

    BOXED: P(C=1)>=n^(-1/4)
           => Q(C=0)<=2^(-n^(3/16)/4).                (2)

All inequalities hold on the stated source range. The bound is on
ordinary monotone circuits, including circuits obtained by fixing
oracle inputs to arbitrary constants.

## 3. Stronger exponent for fixed polynomial sizes

Let a0>=0 and 0<xi<3/8 be fixed real constants. Assume k=k(n)
tends to infinity and k<=n^(1/4), and let s<=n^a0.
Choose a fixed integer ell>=2 satisfying

    (3/4-2*xi)*ell > a0+1,

which is possible since xi<3/8. Eventually ell<=k-1, r<1/2,
and rho>=3/4. Take p=ceil(n^xi), gamma=n^(-1/4).
Then

    M<=ell!*n^(xi*ell),
    A<=(ell!)^2*n^(a0-(3/4-2*xi)*ell-3/4)
      <=(ell!)^2*n^(-7/4)<gamma/2

for sufficiently large n. The negative approximation error obeys

    B <= (4/3)*(ell!)^2*n^(a0+2*xi*ell)*2^(-n^xi)
      <= (4/3)*2^(-n^xi/2)

eventually, since the prefactor aside from 4/3 is a fixed
polynomial in n. Finally,

    m0>=n^(3/4)/(2*ell*k)>=n^(1/2)/(2*ell)>=n^xi

eventually because ell is fixed and xi<1/2.
By (1),

    BOXED: P(C=1)>=n^(-1/4)
           => Q(C=0)<=2^(-n^xi/4).                   (3)

The required threshold in n depends on a0, xi and the growth of k.
This is not a uniform assertion for fixed k or for arbitrary
growing circuit-size exponents. Equation (2) gives a separate
explicit large-size range with a smaller power of n.

## 4. Joint certificates and collision-free rectangles

Let D(x,y) be a supplied robust monotone CLO on these source hard
sets, of source-inclusive size s, with R used oracles. As in
[BIDIRECTIONAL_ORACLE_CERTIFICATES.md](BIDIRECTIONAL_ORACLE_CERTIFICATES.md),
choose arbitrary sufficient positive accepting supports K(u)
and negative rejecting zero supports Z(v). Thus

    D(u,1_K(u))=1,     D(v,1_[R]\Z(v))=0.

Let nu=Pr[K(u) intersects Z(v)]<=mu, where mu is the original
oracle union locality under independent source samples.

Suppose a saturation implication at size s states that
P(C=1)>=gamma implies Q(C=0)<=b, with 0<gamma<1 and 0<b<=1.
For every W subseteq [R], consider the ordinary size-at-most-s
circuit C_W(x)=D(x,1_[R]\W). Monotonicity implies

    P(C_W=1)>=P[K(u) disjoint W],
    Q(C_W=0)>=Q[Z(v) subseteq W].

Consequently,

    BOXED: P[K(u) disjoint W]>=gamma
           => Q[Z(v) subseteq W]<=b.                (4)

This implication is simultaneous for all W; no sampling, union
bound over circuits, or size increase is required.

More generally let X subseteq U and Y subseteq V be a rectangle
of pairs whose selected supports never intersect. Put
W=union_{v in Y} Z(v). Then K(u) is disjoint from W for all u in X
and Z(v) is contained in W for all v in Y. Therefore

    BOXED: P(X)>=gamma => Q(Y)<=b

for every such cross-disjoint rectangle. This is a property of
the selected certificate relation, not of arbitrary unrestricted
circuits. It is stronger than a statement about individual cells.

## 5. Negative-profile mass, entropy and support lower bounds

For each realized negative support label T, define
q_T=Q[Z(v)=T] and a_T=P[K(u) intersects T]. Independence gives
nu=sum_T q_T*a_T. Taking W=T in (4), q_T>b implies a_T>1-gamma.
Hence the total probability of the heavy cells obeys

    BOXED: Q[q_{Z(v)}>b] <= nu/(1-gamma).

In particular every collection L of m distinct labels has mass

    BOXED: sum_{T in L} q_T <= min(1,m*b+nu/(1-gamma)). (5)

The light cells each have probability <=b, so their contribution to
base-two Shannon entropy gives

    H(Z) >= max(0,1-nu/(1-gamma))*log_2(1/b).

No bound on positive or negative overlap was used.

For the polynomial-size source regime in Section 3 with mu<=1/16,
substitute gamma=n^(-1/4) and b=2^(-n^xi/4). At least
1-mu/(1-gamma)>=15/16-o(1) of the negative measure is on light
labels. In particular any collection of labels covering half of
the negative measure must have

    m >= (1/2 - mu/(1-gamma))*2^(n^xi/4)
      >= (3/8)*2^(n^xi/4)

for sufficiently large n (gamma<=1/2).
This strengthens the previous Omega_a(k log n) half-mass bound in
the overlapping asymptotic regime. The earlier finite sampling
theorem retains its independent parameterization.

To count small rejecting supports, for an integer d>=0 the number of
subsets of [R] of size at most d is at most (R+1)^d: encode each
subset by its increasing index sequence padded to length d with
a distinguished dummy index. This includes the d=0 case.
By (5),

    Q[|Z(v)|<=d] <= min(1,(R+1)^d*b+nu/(1-gamma)).   (6)

Since R<=s<=n^a0, we can choose

    d=floor(n^xi/(8*(a0+1)*log_2(n))).

Then (R+1)^d<=2^(n^xi/8), yielding

    BOXED: Q[|Z(v)|>d] >=
               1-mu/(1-n^(-1/4))-2^(-n^xi/8).       (7)

This applies to every sufficient rejecting selector, in particular
to a deterministic minimum-cardinality selector Z_*. Thus at least
15/16-o(1) of the negatives require a minimum number of oracle zeros
of order Omega(n^xi/log n), for any fixed xi<3/8 with xi>0, in
any fixed polynomial-size source family with k tending to infinity
and locality <=1/16. This is a conditional necessary property of
such a supplied CLO, not its construction.

### A negative-overlap size lower bound

There is also a direct restricted-model size consequence from (2).
In the explicit range of Section 2, suppose every negative input
belongs to at most e negative oracle promises (count used oracles),
where e>=1. Then its minimum sufficient zero support is at most e,
so (6) with d=e and Q[|Z|<=e]=1, gamma=n^(-1/4),
mu<=1/16 implies

    (s+1)^e * 2^(-n^(3/16)/4) >= 7/8.

Consequently, for arbitrary s (taking the large-size alternative
when s exceeds the range of (2)),

    BOXED: s>n^(ell/16)
      OR  e*log_2(s+1)>=n^(3/16)/4-1.               (8)

In particular if e=o(n^(1/16)/log n), the second alternative
cannot hold at s<=n^(ell/16) for sufficiently large n, since
ell<=n^(1/8). Thus in this restricted negative-overlap model
s>n^(ell/16), a superpolynomial lower bound when k tends to
infinity. The same conclusion holds with e=0 because (6) then
contradicts total negative mass one for a sufficiently small
ordinary size. No condition on positive overlap A_d is required.

Independently, (7) rules out polynomial-size source CLO families
at locality <=1/16 with negative overlap O(n^c) for any fixed
0<=c<3/8: choose a fixed xi strictly between c and 3/8 and use
n^xi/log n >> n^c. More generally the contradiction holds if at
least half the negative mass admits supports within that budget.

These are genuine restricted CLO lower bounds, not lower bounds
for all robust CLOs or all unrestricted circuits.

## 6. Finite executable regression evidence

Run tools/verify_negative_rejection_saturation.py.
The checker uses exact rational finite source probabilities,
an independent small-instance sunflower approximator, actual
monotone DAGs, vertex-disjoint families, and actual robust
guard CLOs with fixed oracle assignments. It enumerates the
joint coloring-failure event to confirm the product probability
before onto conditioning. It separately tests the probability
counting arguments and sufficient parameter arithmetic.
It does not enumerate asymptotically huge hard sets or infer
an asymptotic statement from empirical tests.

The standalone local execution passed:
- 1,254 indicator families;
- 288 ordinary monotone DAGs and 156,960 hard-input evaluations;
- 270 actual sunflower replacements, including 243 cases with
  positive acceptance greater than the observed directional loss
  (144 of them with nonconstant approximators);
- 30 robust source CLOs, 660 fixed guards, 4,467 negative-label
  checks and 122,544 further hard-input evaluations;
- 12,832 exact-rational mass and subset-count inequalities;
- 32 sufficient large-parameter arithmetic cases.

The general proofs above, not these finite checks, establish the
mathematical statements. No independent external review is claimed.

## 7. Remaining obstacle

The new bound eliminates a substantially larger negative-overlap
restricted class and quantifies the scarcity of heavy rejecting
profiles. But it does not exclude all polynomial-size CLOs with
large negative overlap and constant locality, and it does not
construct a CLO from a small unrestricted circuit for full CLIQUE.
The unrestricted representation theorem remains unproved.
