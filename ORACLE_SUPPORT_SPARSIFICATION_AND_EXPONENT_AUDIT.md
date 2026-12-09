# Accepting-support sparsification, exceptional-oracle tails, and source-exponent audit

> **Two-sided extension:** [BIDIRECTIONAL_ORACLE_CERTIFICATES.md](BIDIRECTIONAL_ORACLE_CERTIFICATES.md) additionally selects sufficient rejecting-zero certificates Z(v) and sparsifies the negative promise sides simultaneously, yielding exact locality Pr[K(u) intersects Z(v)]. [GRAPH_INPUT_LOCALITY_FLOOR.md](GRAPH_INPUT_LOCALITY_FLOOR.md) proves a separate, explicit lower bound on that collision probability from graph coordinates not read by the outer circuit. Neither theorem constructs a robust CLO from an unrestricted circuit.

## Status and purpose (December 9, 2026)

This note gives two **elementary, exact transformations of a supplied robust
monotone circuit with local oracles (CLO)**. They make a quantified
distributional restriction on the number of oracle ones actually **needed**
to accept a positive hard input. They are applicable to the CLIQUE source
hard sets but do **not** manufacture such a CLO from an unrestricted
Boolean circuit, and do not establish P != NP or NP not in P/poly.

It also **corrects a quantitative overclaim made at the preceding checkpoint**.
The 2018 journal statement of Krajíček--Oliveira Theorem 1.2(1) displays
the stronger exponent sqrt(k/d). Its published proof, on page 15,
derives instead a bound of the form (s+1)^(d+1) >= n^Omega(sqrt(k)),
and the later revised arXiv v3 (December 2019), Theorem 2(1), explicitly
states n^Omega(sqrt(k)/d). These are different for growing d.

- 2018 journal source, statement p.4 and proof p.15:
  https://www.dcs.warwick.ac.uk/~igorcarb/documents/papers/KO18.pdf
- 2019 revised preprint, theorem and proof:
  https://arxiv.org/html/1704.06241v3

**Conservative source convention:** For the results below and in the ledger,
use the *proof-supported, revised* lower bound

    size >= n^(c sqrt(k)/d)                        (KO-safe)

for an unspecified positive asymptotic c, with 5<=k<=n^(1/4),
locality <=1/16, and positive overlap A_d. Do not silently replace this
by the stronger n^(c sqrt(k/d)). The stronger journal statement is not
declared false; its displayed proof and revised theorem simply do not
justify the stronger d-dependence without another argument.
The previous claim B>=log_2(k)-O(1) for logarithmic-depth low-defect
transcripts must therefore be **withdrawn**; the supported consequence
is B>=0.5 log_2(k)-O(1).

**Notation trap:** The last paragraph of Section 4 of the article writes
e^d s >= n^Omega(sqrt(k)), where **e denotes the number of oracle
variables**, introduced as y_1,...,y_e, not Euler's number. Reading
that expression as exp(d)*s would give an unjustified and generally much
stronger inference. The explicit proof provides the safe bound
(s+1)^(d+1) >= n^Omega(sqrt(k)); we do not claim a numerical constant.

The complete finite reference checker is
tools/verify_oracle_support_tail.py. The source-size regime and the
distributional approximation estimates reused here are recorded in
[SOURCE_DISTRIBUTIONAL_MONOTONE_BOUND.md](SOURCE_DISTRIBUTIONAL_MONOTONE_BOUND.md)
and [POSITIVE_PROFILE_MASS_BOUND.md](POSITIVE_PROFILE_MASS_BOUND.md).

## 1. Supplied robust circuit and accepting-support selector

Let U,V be finite nonempty **monotonically separable** subsets of
{0,1}^N, meaning no u in U lies coordinatewise below any v in V.
Let D(x,y_1,...,y_R) be a monotone AND/OR DAG which robustly separates
U,V for *every* family of monotone oracle interpretations satisfying

    f_j(U_j)=1,   f_j(V_j)=0,

where each original promise rectangle is U_j x V_j and
U_j subseteq U, V_j subseteq V. No distribution or antichain condition
is required for this section.

For each u in U, suppose we have selected a subset K(u) of oracle
indices satisfying

    K(u) subseteq J(u) := {j:u in U_j},
    D(u, 1_{K(u)})=1.

Here 1_K is a constant Boolean vector, not a claimed *admissible total
oracle interpretation*. A suitable selector exists automatically when
U is an antichain (in particular when U consists of pure k-cliques):
robustness and the least admissible oracle extensions give
D(u,1_{J(u)})=1.

One can choose K(u) to minimize its cardinality, breaking ties
lexicographically. Write w_*(u)=|K_*(u)|. Computing the selector may
require exponential search on a succinct domain. No efficient selector
algorithm is asserted.

## 2. Exact support-sparsification theorem

**Theorem 1 (no additional gates or locality).** For an arbitrary
accepting-support selector K, replace every positive promise side by

    U'_j = {u in U : j in K(u)},    V'_j = V_j.

Keep the outer circuit D exactly as it was. Then:

1. D with these promises remains robust under **all** admissible
   monotone interpretations, with its original size and shared DAG.
2. The new rectangle union B_K is contained pointwise in the
   original union B, so its locality nu_K satisfies nu_K<=mu under
   *every* distribution on U x V.
3. Its positive overlap at u is **exactly |K(u)|**, and its maximum
   overlap is max_u |K(u)|. In particular, if each input has a
   minimum accepting support of size <=d, a size-s, locality<=mu
   robust A_d circuit exists without an increase in size.

**Proof.** Since K(u) subseteq J(u), each U'_j is contained in U_j,
giving the rectangle-union inclusion and exact overlap count.

Fix arbitrary admissible monotone interpretations f'_j of the
new promises. At a positive u, all j in K(u) are forced to one.
All other f'_j(u) are nonnegative Boolean values. Monotonicity of
the outer D in its oracle inputs implies

    D(u,f'(u)) >= D(u,1_{K(u)})=1.

For negatives, define the greatest monotone extension permitted
by the unchanged V_j promise:

    hi_j(x) = 0 iff there exists v' in V_j with x<=v'.

This is a total monotone function. It is also admissible for
the *original* promises: if u in U_j and u<=v' in V_j that would
violate global monotone separability. Every new admissible f'_j
satisfies f'_j(v)<=hi_j(v) at each v in V. Original robustness gives
D(v,hi(v))=0, hence monotonicity of the outer circuit gives
D(v,f'(v))<=0. Thus the new circuit remains robust. QED.

This direct sparsification is different from the
[positive-profile normal form](POSITIVE_PROFILE_NORMAL_FORM.md),
which aims to force A_1 even when accepting supports require
more than one oracle and accordingly pays a factor in profile count.
Theorem 1 instead achieves A_d for free **only if a support of
size at most d already exists at every positive**.

## 3. Exception trimming with one full-negative oracle

Take a selector K and integer d>=1. Let

    H_d = {u in U : |K(u)|>d},    delta_d=Pr_U[H_d].

For each old oracle use the smaller positive promise

    U^d_j = {u in U\H_d : j in K(u)}

with its original negative side V_j. Append one new formal oracle z
with rectangle H_d x V, and set

    D^d(x,y,z)= D(x,y) OR z.

**Theorem 2 (one-extra-oracle clipping).** The new circuit:

- is robust on the full hard domain for all admissible monotone
  interpretations;
- has at most s+2 source-inclusive nodes if D has s;
- satisfies A_d, since positives outside H_d use <=d old
  promises and positives in H_d use *only* z;
- has an exactly computable locality.

Let

    B_K = {(u,v): there exists j in K(u) with v in V_j},
    nu_K = Pr_{U x V}[B_K] <= mu,
    zeta_d = Pr[(u,v) in (H_d x V)\B_K].

Then the oracle union of D^d is precisely

    B^d=(B_K intersect ((U\H_d) x V)) union (H_d x V).

The two parts have disjoint positive coordinates, so

    BOXED: mu^d = nu_K + zeta_d <= nu_K + delta_d <= mu + delta_d.

No extra factor of R, d, or overlap is introduced in the locality
calculation. The inequality may be strict: superseded promises
on the exception set are replaced by a full-negative rectangle,
while irrelevant promises at the low-support positives have been
discarded entirely.

**Proof.** At u outside H_d, the selected K(u) is still forced
to one, so Theorem 1's positive argument proves D=1.
At u inside H_d, the new z is forced to one, so D^d=1.
On every v in V, z is forced to zero. All remaining old
oracles still have negative promise V_j, so the greatest-oracle
argument from Theorem 1 gives D(v,y)=0. Thus D^d is robust.
The overlap, size and rectangle-union calculations follow
directly from the construction. The new oracle is feasible
because H_d x V is monotonically separable. QED.

### A general lower-bound transfer statement

Suppose a size lower-bound theorem says that every robust A_d
separator with locality at most tau has size at least
L(n,k,d). Then Theorem 2 implies the exact logical alternative

    (s+2 >= L(n,k,d))   OR   (nu_K+zeta_d > tau).      (3)

In particular, if s+2<L and nu_K<=tau, then

    zeta_d > tau-nu_K,   delta_d>tau-nu_K>=tau-mu.

This is a useful **distributional high-minimum-support tail
constraint**, not merely a maximum-overlap statement. An
exceptional oracle is allowed to be hard to implement ordinarily;
its locality is paid explicitly by delta_d and is not hidden
inside the circuit size.

For the source CLIQUE hard sets and the *safe revised* KO bound,
take tau=1/16 and an unspecified uniform constant c>0.
When s is below n^(c sqrt(k)/d), (3) forces a positive
tail mass at least the locality slack. For a family of
polynomial-size supplied CLOs s<=n^a, k growing and
mu<=mu_0<1/16, choose a sufficiently small constant
lambda=lambda(a,c)>0 and d=floor(lambda sqrt(k)).
Then for all sufficiently large source parameters,

    Pr_U[w_*(u)>d] > 1/16-mu_0 > 0,

and in particular E_U[w_*(u)]=Omega_a(sqrt(k)).
This implication uses only the proof-backed exponent
sqrt(k)/d. It does **not** claim a tail at d=Theta(k),
which would require the unverified stronger journal exponent.

## 4. A stronger high-probability quantile from directional approximation

The source directional approximation argument already proved in
[POSITIVE_PROFILE_MASS_BOUND.md](POSITIVE_PROFILE_MASS_BOUND.md)
gives a second and often stronger distributional conclusion,
without relying on the disputed KO overlap exponent.

After pruning unused oracle sources, let R<=s and let K_*(u)
be the minimum-cardinality accepting-support selector. Let p_T
be the positive probability of a support-label cell T.

The source directional theorem supplies finite parameters
0<A<1 and c_*=eta-B>0 such that, for any chosen collection
of m distinct support labels, their total probability mass
is bounded by

    sum_{T in selected labels} p_T <= m*A + nu_K/c_*.

There are at most

    M(R,d) = sum_{j=0}^{min(d,R)} binom(R,j)

distinct support labels of cardinality at most d. Therefore

    BOXED: Pr_U[w_*(u) <= d]
           <= min(1, M(R,d)*A + nu_K/c_*).             (4)

This holds for any accepting selector, not only the minimum
selector, with w=|K|. It gives a **quantile** rather than merely
an expectation bound.

In the repository's explicit conservative source regime

    n>=2^256,    5<=k<=n^(1/4),
    ell=floor(sqrt(k)),
    s<=n^(ell/16),    mu<=1/16,

the previously audited directional estimates give

    A<=n^(-ell/16-3/4),    c_*>=1/4.

Since nu_K<=mu, (4) specializes to

    Pr_U[w_*(u)<=d]
       <= min(1, 1/4 + M(R,d)*n^(-ell/16-3/4)).        (5)

For a family with s<=n^a for a fixed exponent a>=0, k growing,
and eventually s<=n^(ell/16), set

    d=floor(ell/(64(a+1))).

The counting inequality M(R,d)<=(R+1)^d<=n^((a+1)d)
then gives the fully explicit estimate

    BOXED: Pr_U[w_*(u)>d]
            >= 3/4 - n^(-3ell/64-3/4).                (6)

Hence **asymptotically at least three quarters of positive
pure k-cliques need Omega_a(sqrt(k)) oracle ones to
certify acceptance in any fixed polynomial-size robust source
CLO of locality <=1/16**.

This is strictly more informative than an expectation-only
Omega(sqrt(k)) statement. It resists the padding of oracle
promises with syntactically used but unnecessary indices,
because w_*(u) chooses a minimum accepting support. It does
not assert that an arbitrary unrestricted Boolean circuit
supplies such a CLO.

For R=0, the same formal bound would contradict the existence
of a small ordinary monotone source separator, consistently with
the established lower bound. For small k, d may be zero and the
inequality remains valid but does not yet supply a growing
asymptotic cardinality threshold.

## 5. Repairing the earlier KW branching claim

The previous [source Bob-depth audit](SOURCE_BOB_BRANCHING_DEPTH_AUDIT.md)
correctly proves that any fixed-order universal scan of all graph
edges has exact worst-case

    D_max=binom(n,2)+binom(k,2),
    B_max=binom(k,2).

Those **exact combinatorial identities are unchanged**.

Its claimed stronger source CLO implication, however, relied on
n^Omega(sqrt(k/d)), as printed in the journal theorem statement,
without reconciling the journal proof or the later arXiv correction.
Using only the supported n^Omega(sqrt(k)/d) with d=2^B, the
valid consequence under delta<=1/16 is

    BOXED: D+1 >= c*(sqrt(k)/2^B)*log_2(n),            (7)

rather than the previously asserted c*sqrt(k/2^B)*log_2(n).

In particular, if D<=C*log_2(n), then (7) entails

    B >= (1/2)*log_2(k)-log_2((C+1)/c).

This still forces Omega(log k) Bob choices in a
logarithmic-depth, low-defect source descent, but with the
weaker coefficient. At delta=0 there are no oracle leaves
and the ordinary monotone formula argument gives the
separate stronger D=Omega(sqrt(k) log n), unchanged by
this correction.

## 6. Finite regression scope

Run:

    python tools/verify_oracle_support_tail.py

The standard-library checker uses **exact rational locality**,
independent monotone-oracle extremal evaluations, and random
admissible total monotone interpretations. It checks:

- a heterogeneous-overlap example with original locality 1/3,
  raw high-overlap clipping locality 2/3, and precise uncovered
  tail mass 1/3;
- 368 randomly generated guarded-CLO domains, 1,396 raw
  clipping variants, including 263 partial-tail examples and
  282 explicit monotone-extension comparisons;
- 480 grouped-source robust CLOs with individually differing
  minimum accepting-support cardinalities, 1,920 support-tail
  constructions, including 744 nontrivial partial-tail cases;
- the actual n=5,k=3 pure-clique versus onto-bipartite source
  hard sets: ten positive graphs, fifteen negative graphs,
  nineteen oracle promises and thresholds 1,2,3;
- 19,962 independent exact-rational subset-distribution
  inequalities for the support-count quantile argument.

No finite test proves the source asymptotic bound or resolves
the journal/arXiv discrepancy. Those source statements and
their hypotheses are documented separately above. This
continuation is a scoped proof and executable regression
record, **not a solution to P versus NP**, and no independent
external mathematical review is claimed.

## 7. Remaining research obligation

The positive-support sparsification and clipping theorem
clarify the high-oracle-load obstruction faced by any small,
low-locality robust representation. They do not produce that
representation from a small unrestricted circuit for the
**full CLIQUE function**, nor prove the necessary locality
or overlap bounds for such a conversion. A full-domain,
graph-sensitive structural theorem or a genuinely different
unrestricted lower-bound argument remains necessary.
