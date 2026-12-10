# Joint certificate inequalities are compatible with polynomial oracle universes

## Scope and result

The previous source theorems force many positive and exponentially
many negative certificate labels for any supplied small low-locality
robust CLO. They also force a strong asymmetric restriction on
every constant fixing of its oracle variables.

This note shows that these **particular abstract profile
inequalities do not by themselves imply a superpolynomial number
of oracle variables**. There are deterministic accepting/rejecting
label maps on the actual source CLIQUE hard sets, with a
polynomial-size oracle universe, low collision locality, large
support sizes, tiny individual cells, and the two simultaneous
cut implications below. Moreover one can realize these exact
labels as unique minimum sufficient oracle certificates of a robust
monotone CLO, with no bound on its outer size.

This is a countermodel to an inference from profile statistics
alone, not a counterexample to the small-CLO lower-bound conjecture.
The realizing outer circuit may have enormous size. No small
unrestricted circuit or P-versus-NP solution is constructed.

## 1. Uniform-subset experiment

Let [R] be an oracle index universe. Choose a set K uniformly from
its a-element subsets, and independently choose Z uniformly from
its b-element subsets. For a fixed T subseteq [R] of cardinality t,

    p(T) = Pr[K subseteq T] = binom(t,a)/binom(R,a),
    q(T) = Pr[Z intersect T=empty] = binom(R-t,b)/binom(R,b),

where a binomial coefficient is zero if its lower argument exceeds
its upper argument. By multiplying successive sampling factors,

    p(T) <= (t/R)^a,
    q(T) <= (1-t/R)^b.                               (1)

The probability of a collision K intersect Z nonempty is

    c0 = 1-binom(R-a,b)/binom(R,b) <= a*b/R,

the last inequality following from a union bound for individual
indices. Equation (1) also gives c0>=1-exp(-a*b/R).

Low collision does not force large monochromatic rectangles in
this relation. Indeed, a rectangle all of whose pairs are
cross-disjoint admits a set T containing every positive label
and disjoint from every negative label in that rectangle (take
the union of its positive labels). Its two masses are at most
p(T) and q(T). Choosing both a and b sufficiently large makes
these two masses severely incompatible.

## 2. Parameter choice and transfer to the actual source sets

Let n tend to infinity, let k=k(n) tend to infinity with
5<=k<=n^(1/4), and write ell=floor(sqrt(k)). Let U be all pure
k-cliques and V all complete exactly-(k-1)-partite graphs, with
their uniform measures P,Q. Put

    a=k,     b=ceil(sqrt(n)),     R=64*a*b,
    gamma=n^(-1/4),
    A0=n^(-ell/16-3/4),
    B0=2^(-n^(2/5)).

Thus R=O(k*sqrt(n))=O(n^(3/4)). The exponent 2/5 is chosen
strictly larger than the entire range xi<3/8 of the preceding
negative saturation theorem.

**Theorem 1 (joint profile compatibility).** For all sufficiently
large n in this growing-k regime there are deterministic maps
K:U -> binom([R],a) and Z:V -> binom([R],b) such that, with
independent uniform u,v,

    1/256 <= nu=Pr[K(u) intersect Z(v) !=empty] <= 1/16, (2)

every individual positive label has mass <=A0, every individual
negative label has mass <=B0, and **simultaneously for every**
T subseteq [R],

    BOXED: P[K(u) subseteq T]>=gamma
             => Q[Z(v) intersect T=empty]<=B0,

    BOXED: Q[Z(v) intersect T=empty]>=1/4
             => P[K(u) subseteq T]<=A0.               (3)

In particular the negative implication in
NEGATIVE_REJECTION_SATURATION.md, with upper bound
2^(-n^xi/4), holds for these abstract profile maps for every
fixed xi<3/8, and the earlier positive directional profile
threshold is satisfied as well. The actual circuit hypotheses
of those theorems are not asserted for these maps.

**Proof.** Assign each u an independent uniform a-element label
and each v an independent uniform b-element label, with the
two complete families independent. Temporarily regard these
maps as random. Let P_emp(T),Q_emp(T) be their empirical
containment and disjointness masses, and p(T),q(T) the ideal
uniform-subset probabilities of Section 1.

We show that some choice satisfies the following **uniform**
error bounds:

    |P_emp(T)-p(T)| <= eps_P=A0/4,
    |Q_emp(T)-q(T)| <= eps_Q=B0/4         for every T. (4)

For each fixed T, the first empirical mass is the mean of
|U| independent Bernoulli variables; the second is the mean of
|V| independent Bernoulli variables. The standard two-sided
Hoeffding bound for a mean of M Bernoulli variables gives
failure probability at most 2 exp(-2 M eps^2).
Union bounding over all 2^R choices of T on both sides is
legitimate although these tests are dependent.

The positive sample size satisfies

    |U|=binom(n,k)>=(n/k)^k>=n^(3k/4),

so

    |U|*eps_P^2 >= (1/16)*n^(3k/4-ell/8-3/2).

This quantity grows faster than R=O(n^(3/4)) as k grows.
With q=k-1, the onto-coloring estimate rho>=3/4 holds
eventually in the stated source range, and each exactly-q-partite
graph has q! labeled colorings. Thus

    |V|=rho*q^n/q! >= (3/4)*q^(n-q)
                    >= (3/4)*2^(n/2)

eventually. It follows that |V|*eps_Q^2 also grows faster than R.
The total failure probability for (4) tends to zero.

For locality, write nu as the mean of the |U|*|V| indicators of
collision. Each has expectation c0 with 1/128<=c0<=1/64:
the upper bound is the union bound, and the lower bound follows
from 1-exp(-1/64)>=1/128. Even indicators sharing one hard
input have covariance zero. For example, conditional on the
shared uniform K, collisions with the independently sampled
Z labels are independent and their conditional probability is
always c0, because K has fixed cardinality. The argument
sharing a negative input is symmetric. Disjoint pairs have
independent indicators. Consequently

    Var(nu) = c0(1-c0)/(|U|*|V|)
             <= 1/(|U|*|V|).

Chebyshev's inequality gives |nu-c0|<=1/256 with probability
tending to one. Combined with (4), this proves the existence of
a choice satisfying (4) and (2).

It remains to check (3) and the cell bounds. Fix a choice with
(4). If P_emp(T)>=gamma, then p(T)>=gamma/2 for large n.
By (1), t/R>= (gamma/2)^(1/k), and therefore

    q(T) <= exp(-b*(gamma/2)^(1/k)) <= B0/2

eventually: since k>=5, b>=sqrt(n), the magnitude of the
exponent is at least 2^(-1/5)*n^(9/20), which grows faster
than n^(2/5). Adding eps_Q proves the first implication.

If Q_emp(T)>=1/4, then q(T)>=1/8 for sufficiently large n.
Equation (1) gives

    t/R <= ln(8)/b,
    p(T) <= (ln(8)/b)^k <= A0/2

eventually, since k grows and the exponent in A0 grows only as
sqrt(k). Adding eps_P proves the second implication.

For a particular a-element label L the event K subseteq L
is precisely K=L, so (4) and
1/binom(R,a)<=(a/R)^a<=n^(-k/2) give its mass <=A0.
For a particular b-element label L take T=[R]\L: the event
Z intersect T=empty is precisely Z=L. The same argument gives
mass <=1/binom(R,b)+eps_Q<=(1/(64k))^b+eps_Q<=B0.
This proves the remaining assertions. QED.

The theorem uses the actual finite source hard-set cardinalities,
not artificially large abstract support alphabets. It is an
existence proof, not an efficient algorithm for finding the maps.

## 3. Realization with unique minimum supports

For all sufficiently large n in the range of Theorem 1,
U union V is an antichain. Distinct members of U are incomparable
because they have equal edge counts. Distinct exactly-q-partite
negative graphs are incomparable: if the edge set of one is
contained in the other, its partition refines in the reverse
direction, and both have exactly q nonempty parts, so the
partitions are equal. No pure k-clique lies below a q-partite
graph by the pigeonhole principle. Finally every negative has
at least n-1 edges (one nonempty proper part and its complement
supply at least n-1 crossing edges); this is greater than
binom(k,2) eventually. Thus no negative lies below a positive.

For any h in this union antichain let

    g_h(x)=AND_{i:h_i=1} x_i.

On the union hard set g_h accepts just h. Define a monotone
outer circuit on the ordinary graph bits and R oracle variables:

    D(x,y) =
      OR_{u in U} (g_u(x) AND AND_{j in K(u)} y_j)
      OR
      OR_{v in V} (g_v(x) AND OR_{j in Z(v)} y_j).

All OR/AND lists may be implemented by binary gates. Give
oracle j precisely the promises

    U_j={u:j in K(u)},    V_j={v:j in Z(v)}.

At any positive u, the restriction D(u,y) is exactly the
conjunction of the K(u) oracle variables, for **every** constant
oracle vector y. At any negative v it is exactly the disjunction
of the Z(v) variables, for every vector y. In particular the
promises force acceptance and rejection for every admissible
interpretation, so D is robust. Its oracle union is exactly
the collision relation in (2).

Moreover an accepting subset of the forced set K(u) can be
sufficient only if it contains all of K(u), and a rejecting
zero subset of Z(v) can be sufficient only if it contains all
of Z(v). Thus these are unique sufficient subsets of their
respective forced promise sets, including unique minimum-cardinality
certificates in the repository's selector convention.

For every oracle fixing that assigns one to precisely T, the
two ordinary hard-side probabilities are exactly

    P[D(u,1_T)=1]=P_emp(T),
    Q[D(v,1_T)=0]=Q_emp(T).

Consequently this actual robust CLO realizes (3) and the cell
bounds exactly, with polynomial oracle count and all ordinary
graph coordinates available. Its positive support load k and
negative load ceil(sqrt(n)) are also consistent with the
previous necessary minimum-support lower bounds.

The outer circuit, however, has a term for each hard input
and is potentially exponential in the succinct graph
parameter. Nothing in the profile construction gives a
polynomial-size outer circuit.

## 4. Why efficient realization cannot simply be assumed

In fact the random positive maps used in the existence proof
can simultaneously be chosen so that no Boolean circuit of
size at most floor(n^(k/4)) computes **all of the specified
positive slices** D(u,y)=AND_{j in K(u)} y_j for every y.

Here is a counting proof for this extra assertion. Such a circuit
determines its whole K map uniquely: for each u, evaluate its
slice on the all-ones oracle vector with coordinate j alone
changed to zero. The output is zero exactly for j in K(u).
There are binom(R,k)^|U| equally likely positive maps.
The number of fan-in-two AND/OR/NOT circuits with at most s0
gates and m=N+R available input bits and constants is at most

    2^O((s0+1)*log_2(m+s0+2)),

by listing, in a topological order, the gate type, at most two
predecessor indices, and an output index. This upper bound
allows free input nodes and so also bounds source-inclusive
circuits. With s0=floor(n^(k/4)), its logarithm is
O(n^(k/4)*k*log n), whereas the logarithm of the number of
positive maps is at least
|U|*k*log_2(R/k) >= n^(3k/4)*k*log_2(R/k).
The proportion of maps with an exact positive-slice circuit
of this size therefore tends to zero. By another union bound
we can choose maps satisfying Theorem 1 and excluding such a
circuit. The threshold n^(k/4) is superpolynomial for growing k.

**Important scope:** this is a counting lower bound for a
specified (generally random, non-explicit) table of oracle
slices. It is not a lower bound for every possible robust CLO
using those promise rectangles; such a CLO need not have the
specified slices for all y. It is also not a circuit lower bound
for full CLIQUE or any uniform NP-complete language.

## 5. What this eliminates and what remains

A proof using only the low collision probability, the two
constant-fixing cut implications of (3), the earlier positive
profile mass threshold A0, the stronger negative threshold B0,
and polynomially many available indices cannot infer that the
number of indices is superpolynomial. These conditions are
jointly satisfiable, even by uniquely necessary labels on the
exact source hard sets with an unbounded-size realization.
They are also consistent with the constant-fixing product
bound R*nu>=1/16 for large n.

This does not rule out a size lower bound using those
inequalities **together with a new gate-structure argument**
that constrains their efficient realization. Nor does it cover
every conceivable strengthened profile condition, such as
bounds for large compositions of differently fixed guards.
The [frontier abstraction and branching budgets](ORACLE_FRONTIER_ABSTRACTION.md)
provide one concrete structural direction. The full unrestricted
circuit-to-useful-CLO implication remains open.

## 6. Finite verification

Run tools/verify_oracle_frontier_and_profile_barrier.py.
The checker independently tests exact hypergeometric cut
probabilities and collision union bounds over 5,602
cardinality/cut cases. It constructs twelve actual source
monotone DAGs for the explicit antichain extension on
(n,k)=(5,3),(6,3),(7,4), and evaluates all oracle assignments
on each hard input using bitset truth tables. It verifies
the exact AND/OR slice identities (and hence the unique
sufficient subsets), robust extremal evaluations, equality
of the collision relation and oracle union, and constant-fixing
masses.

The local execution checked 1,648 hard inputs, 131,840
oracle-vector evaluations and 960 constant-fixing cuts in
these twelve circuits. The finite fixtures verify the exact
combinatorial identities, not the asymptotic concentration
statement; the latter follows from the written Hoeffding and
second-moment arguments. No independent external review is
claimed.
