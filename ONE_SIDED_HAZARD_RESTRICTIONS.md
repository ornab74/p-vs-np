# One-sided hazard extraction and induced-subgraph restriction bounds

## Scope and dependencies

This follows research idea 299: normalize a hypothetical small unrestricted
full-CLIQUE circuit to definitely accept partial pure clique certificates
under strong Kleene three-valued logic. The extraction connection between
hazard-free and monotone complexity is established mathematics:
- Ikenmeyer et al., On the complexity of hazard-free circuits, JACM (2019).
- Jukna, Notes on Hazard-Free Circuits, SIAM J. Discrete Math. (2021),
  https://doi.org/10.1137/20M1355240.
For the quantitative monotone CLIQUE lower bound use Blasiok--Meierhoefer,
Hardness of Clique Approximation for Monotone Circuits, CCC 2025,
Corollary 5, https://doi.org/10.4230/LIPIcs.CCC.2025.4:
for fixed delta>0 and k<=m^(1/2-delta)/(log m)^2, the monotone
circuit complexity is m^Omega(delta^2 k).

We give elementary quantitative consequences for a supplied unrestricted
circuit: partial stable acceptance, sufficient known zero edges, induced
subgraph restriction, the geometry of sufficient zero edges, and a
separate stable witness selection barrier. We make no literature priority
claim or unrestricted lower-bound claim.

## 1. Definitions and lower-endpoint extraction

Let n>=k>=2, V=[n], E=binom(V,2), and C be a fan-in-two DeMorgan
circuit computing full k-CLIQUE. Internal AND and OR gates are counted
in s; constants and input literals are free. An unrestricted Boolean
AND/OR/NOT DAG can be put in this form using both polarities of each gate,
with linear internal gate overhead. Let L(m,k) be the minimum ordinary
monotone AND/OR gate count for k-CLIQUE on m vertices. For applications
take k>=3 and m>=k so L(m,k)>0.

Write u_S for the pure k-clique on S and p_(S,Z) for the partial graph
with known ones E(S), known zeros Z subseteq E minus E(S), and all other
coordinates unknown. In particular p_S=p_(S,empty). Every completion
is a YES instance. The circuit's three-valued evaluation may be unknown.
For a DeMorgan DAG, the lower Boolean endpoint of its evaluation is
obtained by using the lower endpoint of each literal separately and
evaluating ordinary Boolean AND/OR gates. This follows by induction;
unknown maps to interval [0,1], and AND/OR act on both endpoints
monotonically. The lower endpoint equals one precisely when the
three-valued evaluation is definitely one. Refining partial inputs
cannot change definite acceptance to anything else.

Let C^+(x) replace every negative input literal with zero. Because
C is monotone in independent literal rails, C^+(x)<=C(x)=CLIQUE(x).
It accepts u_S iff C(p_S)=1. If all p_S are definitely accepted,
then C^+ accepts every minimal YES input and thus every YES graph.
It computes full CLIQUE monotonically with at most s gates. Conversely
a monotone exact CLIQUE circuit definitely accepts every p_S. Hence
the minimum one-sided-hazard-free complexity in this model is
exactly L(n,k). This is a special case of the established
hazard-free/monotone connection.

## 2. Permutation cover and edge-mask bounds

Any ordinary monotone underapproximation M<=CLIQUE_(m,k) of
size s accepting fraction a>0 of pure cliques yields an exact
monotone circuit of size at most

    (s+1)*(ln binom(m,k)+2)/a.

Take R=ceil((ln binom(m,k)+1)/a) independent uniform vertex
permutations, OR the R relabeled copies of M, and union bound
the miss probability by binom(m,k)*exp(-a R)<1. Some fixed
list of permutations covers all minimal positives, and OR
preserves soundness. Therefore

    a <= (s+1)*(ln binom(m,k)+2)/L(m,k).                 (1)

For m=n this bounds the fraction of definite p_S directly.

More generally let a_t be the fraction of S with a sufficient
known-zero set Z of size <=t. For T a set of edge coordinates,
fix x_e=0 and NOT x_e=1 on T, and set remaining negative
literals to zero. The resulting M_T is at most
CLIQUE(x with T deleted)<=CLIQUE(x). For independent Bernoulli(q)
membership in T, a good S is accepted with probability at least
q^t*(1-q)^b, b=binom(k,2), because it suffices that Z subset T
and T avoid E(S). Applying (1) in expectation and taking
q=t/(t+b), for integer t>=1 gives

    a_t <= ((s+1)*(ln binom(n,k)+2)/L(n,k))
            * [e*(1+b/t)]^t.                            (2)

Here (1+t/b)^b<=e^t. For k=floor(n^(1/4)), polynomial s,
and t=o(k), the right side is n^-Omega(k).

## 3. Induced-subgraph restriction amplification

Define r_C(S) to be the minimum cardinality of R subseteq V-S
such that C is definitely one on p_(S,Z_R), where
Z_R=E minus E(V-R), all edges incident to R. This is finite
because R=V-S leaves the pure clique fully specified. Let a_r
be the fraction of S with r_C(S)<=r.

Theorem. For k<=m<=n-r and L(m,k)>0,

    a_r <= [(s+1)*(ln binom(m,k)+2)/L(m,k)]
            * binom(n-k,m-k)/binom(n-k-r,m-k).           (3)

Proof. Choose a uniform m-set A, then a uniform k-set S inside A.
This is equivalent to choosing S uniformly and A uniformly among
its m-supersets. Restrict C to all outside-A edges zero, keep
positive inside-A literals, replace negative inside-A literals
by zero. Denote the resulting monotone circuit on E(A) by M_A.
For every inside-A graph it is no larger in value than C on
the same graph padded by isolated vertices. Thus it is sound
for CLIQUE_(m,k) (k>=2) and has <=s gates.

By the literal lower-endpoint identity, M_A(u_S)=1 iff C
definitely accepts the partial clique with all outside-A edges
zero. For each S counted by a_r, choose a sufficient R_S of
size <=r. If R_S avoids A, the outside-A zero mask refines
the sufficient assignment. Therefore M_A(u_S)=1. Conditional
on S, the avoidance probability is at least

    Q=binom(n-k-r,m-k)/binom(n-k,m-k).

The average fraction of pure cliques accepted by M_A is at
least a_r Q, and by (1) each M_A has accepted fraction at
most the first factor of (3). Rearrange. QED.

For k=ceil(log_2 n), fixed epsilon>0, m=ceil(k^(2+epsilon/2)),
r=floor(n/k^(1+epsilon)) (equivalently use log_2 n instead of
k in this last denominator), the cited monotone bound gives
L(m,k)>=m^(c_epsilon k) for a positive constant c_epsilon.
Indeed k<=m^(1/2-delta)/(log m)^2 for some fixed delta>0
and sufficiently large n. Write Q as the product over
i=0,...,m-k-1 of (1-r/(n-k-i)); since r/(n-m)<=1/2
eventually, -ln Q<=2r(m-k)/(n-m)=O(k^(1-epsilon/2)).
For any fixed polynomial-size exponent a with s<=n^a,
ln(s+1)=O(k), whereas ln L(m,k)=Omega_epsilon(k ln k).
Consequently

    Pr[r_C(S)<=n/(log_2 n)^(1+epsilon)]
           <= n^-Omega_epsilon(log log n).             (4)

All asymptotics are for sufficiently large n depending on
the fixed epsilon and size exponent. In particular a proposed
conversion guaranteeing inverse-polynomial fraction of stable
certificates after isolating n/(log_2 n)^2 external vertices
would suffice for the circuit lower-bound program, but we
have not proved such a conversion.

## 4. Refined zero-edge geometry

For a sufficient known-zero set Z of a clique S, let W be
the outside vertices incident to an edge of Z with its
other endpoint in S. Write c_Z=|W| and
d_Z=|Z intersect E(V minus (S union W))|. Let a_(c,d)
be the fraction of S for which some sufficient Z has
c_Z<=c and d_Z<=d.

Theorem. For 0<p<1 put mu=p(n-k) and
m0=k+floor(mu/2). When L(m0,k)>0,

    a_(c,d) <= [ exp(-mu/8)
              + (s+1)*(ln binom(n,k)+2)/L(m0,k) ]
                / [(1-p)^c*(1-p^2)^d].                 (5)

Proof. Choose uniform S, then retain S and independently
retain each vertex outside S with probability p to obtain A.
Conditional on A, S is uniform among its k-subsets, since
the probability of any such pair is proportional only to |A|.
For a sufficient Z, the probability A contains no edge of Z
is at least (1-p)^c_Z*(1-p^2)^d_Z. First avoid W, then for
each remaining zero edge require that its endpoints do not
both survive. These are decreasing events on independent
Bernoulli coordinates, so their intersection probability is
at least the product of their probabilities by Harris's
inequality. For completeness, positive association of two
monotone functions in the same direction follows inductively
by conditioning on the last bit: the conditional covariance
terms are nonnegative by induction, and the conditional
means move in the same direction. Iterate over indicators
of the decreasing events (their conjunction is decreasing).
This establishes the product lower bound.

If A contains no edge of Z, then isolating V-A fixes every
edge of Z to zero without removing any clique edge. Thus the
M_A from Section 3 accepts u_S. The acceptance probability
is at least a_(c,d)*(1-p)^c*(1-p^2)^d.

On the other hand |A|=k+Bin(n-k,p); the Chernoff lower-tail
bound gives Pr[|A|<m0]<=exp(-mu/8). On every A of size >=m0
apply (1), use ln binom(|A|,k)<=ln binom(n,k) and
L(|A|,k)>=L(m0,k) by isolation restriction. The expectation
is bounded by the numerator of (5). Rearranging proves it.

For k=ceil(log_2 n), fixed epsilon>0, choose p=k^(2+epsilon)/n,
c=floor(n/k^(1+epsilon)), d=floor(n^2/k^(3+2epsilon)).
Then p c<=k, p^2 d<=k and p tends to zero, so the denominator
is >=exp(-O(k)). The tail term is exp(-Omega(k^(2+epsilon))),
and the lower bound for L(m0,k) is exp(Omega_epsilon(k ln k)).
With s polynomial, (5) implies

    a_(c,d) <= n^-Omega_epsilon(log log n).              (6)

This does not assert such certificates exist. It says the
joint occurrence of these two budgets must be rare if a
small unrestricted circuit is supplied. Outside zero edges
already incident to W are not double-counted.

## 5. Stable witness-list selection obstruction

Let any deterministic procedure on Boolean graphs output a
list of at most ell valid k-cliques (it need not have bounded
circuit size). Say S is stable after isolating R subseteq V-S
if S is in the list on every completion of p_(S,Z_R).
Let b_r be the fraction of S having such an R of size <=r.

For k<=m<=n-r,

    b_r * binom(n-k-r,m-k)/binom(n-k,m-k)
            <= ell/binom(m,k).                         (7)

Indeed sample (S,A) as in Section 3, and choose a sufficient
R for each stable S. If A avoids R, the graph K_A with all
other vertices isolated completes p_(S,Z_R), so the procedure
must list S on K_A. For fixed A at most ell of its k-subsets
are listed there. Average both counts to obtain (7).

At r=0 and m=n this gives b_0<=ell/binom(n,k); in particular
a unique-witness selector can guarantee stability on at
most one pure clique partial certificate, independently of
its complexity. This applies when a fixed witness output is
definite under three-valued semantics, because definite
outputs agree with all completions and the pure clique has
only one witness. It does not constrain stable Boolean
acceptance without committing to a stable witness.

For k=floor(n^(1/4)), any fixed 0<eta<1 and r<= (1-eta)n,
take m=k+floor(eta k/4). For large n, Q in (7) is at least
(eta/2)^(m-k). Since binom(m,k)>= (k/(m-k))^(m-k),
their product is at least 2^(m-k). Thus for ell polynomial,
b_r<=exp(-Omega_eta(k)). Stable polynomial-size lists
therefore need isolation of nearly all vertices for a
nonnegligible fraction of certificates in this regime.

## 6. Normalization remains the missing theorem

Syntactic padding prevents automatic bounds on a supplied
representation. Append the conjunction of x_e OR NOT x_e
over all edge coordinates to any correct C. It preserves
its Boolean function with O(n^2) additional gates, but
requires all edges to be known before definite acceptance.
For k>=2 it has r_C(S)=n-k: if any external vertex survives,
its edge to S is still unknown.

The theorem needed is existential (an equivalent efficient
representation), not a claim about every supplied circuit.
Neither finding clique witnesses by self-reducibility nor
the probability inequalities above proves this existence.
In fact an implication from NP subseteq P/poly to the
stated small stable-representation condition, together with
(3), is logically equivalent to NP not subseteq P/poly
(the reverse implication holds vacuously). The reformulation
is a potentially more tractable proof target, not a weaker
complexity separation. No proof of P vs NP follows yet.

## 7. Finite verification

Run tools/verify_hazard_restrictions.py. It checks soundness
on explicit padded clique-DNF circuits, the finite
restriction probability inequality, exact zero-geometry
probabilities using rational arithmetic, and the stable
witness-list counting inequality on exhaustive small
partial assignments with lexicographic witness lists.
These tests do not synthesize optimal circuits or prove
asymptotic lower bounds. The proofs above establish the
quantitative statements. No independent external mathematical
review or originality claim is made.
