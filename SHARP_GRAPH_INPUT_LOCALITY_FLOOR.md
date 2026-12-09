# Asymptotically sharp graph-input locality floor for source CLIQUE

## Result and scope

[GRAPH_INPUT_LOCALITY_FLOOR.md](GRAPH_INPUT_LOCALITY_FLOOR.md) proved that
for any robust monotone CLO whose reachable outer DAG directly reads
only a set S of ordinary graph edges, its oracle locality is at least

    m_on(S) = Pr[no oriented witness occurs in S].

That floor is attainable with unrestricted outer size by singleton
positive guards. Its earlier first-moment bound used only |S|.
We now determine the optimal floor asymptotically for sparse read sets,
with no restriction on oracle count, overlap, or circuit depth.

Let k tend to infinity with 3<=k<n and k<=n^(1/4), and put N=binom(n,2).
For t ordinary read edges define

    lambda=t*k/[n*(n-1)] = t*k/(2*N).

For each fixed C>0, uniformly over integral t with 0<=lambda<=C,

    BOXED: min_{S:|S|=t} m_on(S)=exp(-lambda)+o(1).   (1)

For a fixed target locality 0<tau<1, the minimum number of distinct
ordinary graph edges needed when the robust CLO's outer size is
**unrestricted** therefore satisfies

    BOXED: t_min(tau)=(ln(1/tau)+o(1))*n*(n-1)/k.     (2)

In particular, at tau=1/16, every such robust source CLO must read
at least (ln 16-o(1))*n*(n-1)/k distinct ordinary graph edges.
This improves the earlier coefficient 15/16, by roughly a factor of
2.96 asymptotically. It is still a polynomial bound, not a
superpolynomial or unrestricted circuit lower bound.

## 1. Source sampling and reduction to proper coloring

Let B be a uniformly random k-subset of the n graph vertices, so
the positive graph u is the pure clique on B. Let q=k-1. First
draw chi uniformly from all q^n colorings, independently of B.
Let rho=Pr[chi is onto]. The source negative measure is exactly
this distribution conditioned on being onto.

Write

    m_0(S)=Pr_{B,chi}[chi is proper on H=S[B]],

where H is the induced graph on B with edge set consisting of
those read edges whose two endpoints lie in B. This equals the
probability of no oriented witness among S before onto conditioning:
an oriented witness is an edge inside B whose endpoints have equal
colors in chi.

For any event E on the product space, the law of total probability
gives

    |Pr[E|onto]-Pr[E]| <= 1-rho.

The source onto estimate from the distributional note gives
1-rho<=k^2/n in our range, which tends to zero (indeed <=1/k^2).
Consequently

    |m_on(S)-m_0(S)| <= 1-rho.

Write X=|E(H)|. Its expectation over B is exactly

    E[X]= t * k(k-1)/(n(n-1)) = q*lambda.             (3)

The following bound works uniformly over the structure of S.

## 2. Lower bound by a degeneracy ordering

A graph with x edges has a vertex ordering in which every vertex
has at most floor(sqrt(2x)) earlier neighbors. To see this,
each nonempty subgraph has a minimum degree b, and if b>0
it has at least b+1 vertices and hence at least b(b+1)/2
edges. Therefore b<=floor(sqrt(2x)). Repeatedly delete a
minimum-degree vertex and reverse the deletion order.

For a graph H with earlier-neighbor counts d_i in this order,
sum_i d_i=x. For independent uniform q-colors, exposing the
vertices in this order, conditional on all previously exposed
vertices being properly colored, at most d_i colors are forbidden.
If max_i d_i<q, the proper-coloring probability is at least

    product_i (1-d_i/q).

For any real z in [0,1/2], ln(1-z)>=-z-z^2. This follows
by differentiating ln(1-z)+z+z^2, whose derivative is
z*(1-2z)/(1-z)>=0 and whose value at zero is zero.

Choose an integer cutoff L>=1 with
d=floor(sqrt(2L)) and 2d<=q. When X<=L, the ordering above has
max_i d_i<=d and sum_i d_i^2<=d*X. Hence

    Pr[proper on H | B]
      >= exp(-X/q-d*X/q^2)
      >= exp(-X/q-d*L/q^2).

Dropping the contribution of X>L, then using Jensen's inequality
for the convex function exp(-X/q) and Markov's inequality for
integer X, yields

    m_0(S) >= exp(-d*L/q^2)
               * ( E[exp(-X/q)] - Pr[X>L] )
             >= exp(-d*L/q^2)
               * ( exp(-lambda) - q*lambda/(L+1) ).

After onto conditioning, we have the explicit finite inequality

    BOXED: m_on(S) >= max(0,
          exp(-d*L/q^2)*(exp(-lambda)-q*lambda/(L+1))
             -(1-rho)).                                   (4)

The inequality may be vacuous at small k; that does not affect its
validity. It does not assume that the induced read edges are
independent, which would be false for general S.

For the growing-k range choose L=floor(k^(7/6)).
Then d<=sqrt(2L)=O(k^(7/12)); 2d<=q eventually.
The exponential correction d*L/q^2 is O(k^(-1/4)),
and q*lambda/(L+1)=O_C(k^(-1/6)) for lambda<=C.
Equation (4) implies, uniformly over all S of size t,

    m_on(S) >= exp(-lambda)-O_C(k^(-1/6)+k^2/n).      (5)

This establishes a uniform lower bound, not a typical-read-set
claim.

## 3. Matching upper bound by random fixed-size read sets

Independently of B and chi, sample S uniformly among the t-subsets
of all N graph edges. Let W count all oriented witness edges in
the pair (u,v) before onto conditioning, namely

    W=sum_{a<b, a,b in B} 1[chi(a)=chi(b)].

For any fixed B, each equality indicator has probability 1/q.
Two distinct equality indicators are pairwise independent:
disjoint endpoint pairs involve independent colors; for pairs
sharing one endpoint the joint event has probability 1/q^2.
Consequently

    E[W]=binom(k,2)/q=k/2,
    Var(W)=binom(k,2)*(1/q)*(1-1/q)<=k/2.

These equalities/inequality also hold for random B because the
conditional distribution of W depends only on k.

Given W=w, the probability that S misses all witnesses is

    binom(N-w,t)/binom(N,t),

interpreted as zero when t>N-w. This is at most
(1-t/N)^w<=exp(-t*w/N). One can see the first inequality by
considering the probability each of the w fixed witness
coordinates is absent in a uniform t-subset: successive
conditional factors are 1-t/(N-i), i=0,...,w-1, provided
the event is possible.

On the nonnegative reals the derivative of exp(-t*x/N)
has absolute value at most t/N. By Cauchy--Schwarz,

    E_S m_0(S)
      <= E[exp(-t*W/N)]
      <= exp(-t*(k/2)/N)+(t/N)*E|W-k/2|
      <= exp(-lambda)+lambda*sqrt(2/k).

The same conditioning estimate used in Section 1 gives

    BOXED: E_S m_on(S)
            <= exp(-lambda)+lambda*sqrt(2/k)+(1-rho).       (6)

There exists a deterministic set S of exactly t edges attaining
at most this average. No efficient algorithm for finding an
optimal set is claimed.

Combining (5) and (6) proves the uniform asymptotic identity (1).
The proof uses the first two moments of W only; it does not
assume independent witness indicators or a Poisson limit theorem.

## 4. Consequences for robust CLOs and optimality

For any fixed S, the original graph-input floor theorem shows
that every robust CLO reading only S has locality at least
m_on(S). Moreover the earlier singleton-positive guard
construction attains that exact locality using no graph edges
outside S. Its size and number of oracles can be exponential.
Thus minimizing over read sets of size t establishes exactly the
quantity in (1) when size is unrestricted.

Fix tau strictly between zero and one. For arbitrary fixed
epsilon>0 sufficiently small, if

    t<= (ln(1/tau)-epsilon)*n*(n-1)/k,

then (5) eventually gives m_on(S)>tau for every such read set.
Conversely, take t to be the ceiling of
(ln(1/tau)+epsilon)*n*(n-1)/k. This is at most N for all
sufficiently large k, and (6) yields a read set with
m_on(S)<=tau eventually. Using the guard construction gives
a robust CLO of that locality, albeit with no polynomial
size guarantee. Letting epsilon tend to zero proves (2).
If a candidate circuit has a read count with unbounded lambda,
the stated lower bound is automatic; the lower argument only
needs the uniform bounded-lambda range.

Thus graph-input support alone cannot yield a superpolynomial
lower bound: it has an asymptotically sharp polynomial
threshold. Any further size lower bound must use the circuit
computation, oracle complexity, or structural constraints in
addition to which graph edges are read.

## 5. Finite verification

Run tools/verify_negative_profiles_and_edge_floor.py. The second
part enumerates coloring masks and exact proper-coloring
probabilities, checks minimum-degree elimination and the rational
greedy product bound for 33,860 graph/color cases, and checks the
analytic exponential bound in 26,312 of them. It also checks the
exact mean and variance identities for W for k=3,...,6.

The third part independently enumerates source witness masks and
tests 1,576 read sets, including every subset for n=4 and n=5,
1,942 checks of the finite lower bound (4), and 94 exact
hypergeometric averages and checks of (6). For the exhaustive
small domains the exact averages are independently compared to
the averages over all read sets of each cardinality.
The probability counts and product bounds are exact rational
computations; comparisons involving exp and sqrt use floating
point with a tolerance. The asymptotic result follows from
the displayed inequalities, not from these numerical tests.

This is an asymptotically optimal **input-support** result for
the source CLO model with unbounded size, not an optimal-size
construction and not an unrestricted circuit lower bound.
No external independent review or solution of P versus NP
is claimed.
