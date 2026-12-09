# Bidirectional oracle certificates and exact collision locality

> **Later consequence:** [NEGATIVE_PROFILE_SAMPLING_BOUND.md](NEGATIVE_PROFILE_SAMPLING_BOUND.md) uses both selectors to prove a negative-label concentration lower bound via an AND of sampled constant-fixed guards. For a polynomial-size source CLO with locality <=1/16, covering half the negative measure takes Omega(k log n) distinct support labels in the stated growing-k regime. No positive/negative overlap hypothesis is required.

## Status and motivation

This note refines the supplied robust monotone-CLO model by shrinking **both**
positive and negative oracle promise sides at once. The resulting locality is
exactly a product-distribution collision probability between independently
selected accepting and rejecting oracle certificates. Two exceptional oracles
can also cap both certificate sizes at a transparent locality price.

The construction is elementary. Its input is an **already supplied robust
CLO**, not a small unrestricted Boolean circuit. It is therefore a
restricted-model normalization and a new way of expressing the open conversion
obligation, not a proof that P differs from NP.

The positive-only version and its high-probability source lower bound appear in
[ORACLE_SUPPORT_SPARSIFICATION_AND_EXPONENT_AUDIT.md](ORACLE_SUPPORT_SPARSIFICATION_AND_EXPONENT_AUDIT.md).
The exact extremal-oracle semantics are in
[ROBUST_CLO_CHARACTERIZATION.md](ROBUST_CLO_CHARACTERIZATION.md).
The present note establishes the symmetric negative transformation and the
joint quantifier that the positive-only theorem does not provide.

## 1. Setup and independent certificates

Let U,V be nonempty, separately antichain subsets of {0,1}^N with no u in U
coordinatewise below v in V. Let D(x,y_1,...,y_R) be a monotone AND/OR DAG
with ordinary positive graph inputs, constants and oracle input sources. The
oracle j has promise rectangle U_j x V_j, U_j subseteq U, V_j subseteq V.
Robustness means correct separation for **every independent family of
admissible total monotone oracle functions**.

Define forced promise profiles

    J(u)={j:u in U_j},     I(v)={j:v in V_j}.

Because U and V are antichains, the least admissible oracle values at u are
1_{J(u)}, while the greatest admissible values at v are 1_{[R]\I(v)}.
Robustness gives

    D(u,1_{J(u)})=1,     D(v,1_{[R]\I(v)})=0.

Choose any deterministic **accepting certificate selector** K(u) subseteq
J(u) satisfying D(u,1_{K(u)})=1, and independently choose any **rejecting
certificate selector** Z(v) subseteq I(v) satisfying

    D(v,1_{[R]\Z(v)})=0.

Such selectors exist by taking K(u)=J(u) and Z(v)=I(v). They are not
claimed to be efficiently computable on succinct exponential hard sets.
An empty K is permitted when acceptance needs no oracle; an empty Z is
permitted when rejection needs no oracle.

## 2. Simultaneous promise-sparsification theorem

**Theorem 1.** Keep the outer DAG D unchanged and replace every oracle promise
rectangle by

    U'_j={u in U:j in K(u)},
    V'_j={v in V:j in Z(v)}.

The resulting CLO is robust. Its number of gates and oracle sources is
unchanged. Its oracle union is

    E_{K,Z}={(u,v) in U x V:K(u) intersect Z(v) is nonempty},

which is a subset of the original union. Under any distributions p on U and
q on V its locality is **exactly**

    nu_{K,Z}=Pr_{u~p,v~q}[K(u) intersect Z(v) != empty]
            <=mu_original.                                      (1)

Positive promise overlap at u equals |K(u)|, and negative promise overlap at
v equals |Z(v)|. Thus the two types of overlap can be trimmed simultaneously
without a size or locality increase, *provided the chosen support cardinalities
are already small*.

**Proof.** The positive and negative new sides are subsets of the corresponding
old sides. Since the global hard pair is monotonically separable, the new
promises admit total monotone interpretations; the ordinary upward extension
of U'_j is a witness to feasibility.

Fix arbitrary admissible functions f'_j for the new promises. On any
positive u, all j in K(u) have f'_j(u)=1. Therefore, by monotonicity of D in
its oracle inputs,

    D(u,f'(u))>=D(u,1_{K(u)})=1.

On any negative v, all j in Z(v) have f'_j(v)=0, so

    D(v,f'(v))<=D(v,1_{[R]\Z(v)})=0.

The argument holds independently for every admissible choice of functions.
The rectangle union contains (u,v) exactly when some index j belongs to
both K(u) and Z(v), proving the identity and pointwise containment.
Overlap counts follow from the definitions. QED.

**Finite-source consequence.** In the source CLIQUE parameter regime of
[SOURCE_DISTRIBUTIONAL_MONOTONE_BOUND.md](SOURCE_DISTRIBUTIONAL_MONOTONE_BOUND.md),
if D has size s<=L_0=n^{floor(sqrt(k))/16} and R is its number of used oracle
variables, the previously proved overlap-free constant-fixing theorem applies
to the newly sparsified circuit. Consequently **every pair of selectors**
K,Z satisfies

    BOXED: R * Pr[K(u) intersect Z(v) != empty] >= 1/16.      (2)

This is a universal cross-certificate collision constraint on every supplied
small robust source CLO. No choice of rejecting certificates can completely
avoid the accepting certificates when R is polynomial and locality is below
the displayed bound. Equation (2) is not a statement about an arbitrary
unrestricted circuit; both selectors are defined from a robust CLO.

## 3. Two exceptional oracles clip both sides simultaneously

Fix thresholds d,e>=1. Let

    H_+={u:|K(u)|>d},       delta_+=p(H_+),
    H_-={v:|Z(v)|>e},       delta_-=q(H_-).

For each original oracle j retain only the doubly trimmed promises

    U_j^{d,e}={u outside H_+:j in K(u)},
    V_j^{d,e}={v outside H_-:j in Z(v)}.

Add two new independent oracle inputs z_+ and z_- with promise rectangles

    z_+: H_+ x V,          z_-: U x H_-.

Define the monotone outer circuit

    D^{d,e}(x,y,z_+,z_-)=(D(x,y) OR z_+) AND z_-.

**Theorem 2.** This circuit is robust under every admissible interpretation;
it adds at most four source-inclusive nodes. Its positive overlap is at most
d+1, and its negative overlap is at most e+1. If

    nu_low=Pr[K(u) intersect Z(v) !=empty,
              u not in H_+,v not in H_-],

then its locality is exactly

    BOXED: mu^{d,e}=nu_low + delta_+ + delta_- - delta_+delta_-.

In particular,

    mu^{d,e} <= nu_{K,Z}+delta_++delta_- - delta_+delta_-
             <= mu_original+delta_++delta_- - delta_+delta_-.

**Proof.** On a positive u outside H_+, the selected K(u) is forced to one
by the retained old promises; hence D accepts u. On a positive u in H_+,
z_+ is forced to one and z_- is forced to one at every u in U, so the
outer AND accepts. On every negative v outside H_-, z_+ is forced to zero
and Z(v) is forced to zero by retained old promises, hence D rejects; the
outer AND rejects regardless of z_-. On a negative v in H_-, z_- is
forced to zero, so rejection holds independently of all other values.

On low-positive inputs the old positive overlap is at most d and z_- adds
one; on exceptional positives the old positive promises are absent and the
two new oracle positives add at most two. Since d>=1, both cases are at most
d+1. Similarly, the negative overlap is at most e+1.

The union of the new oracle rectangles consists of three disjoint regions:
the low-low collision relation, all pairs with u in H_+, and all pairs with
v in H_- but u outside H_+. Product independence makes the latter two
regions have total mass delta_+ + delta_- - delta_+delta_-.
This proves the exact formula. QED.

### Lower-bound use and its limitation

For any separately established source A_{d+1} size lower bound L(n,k,d+1)
valid at locality at most tau, Theorem 2 gives the case split

    (s+4>=L(n,k,d+1)) OR
    (nu_low+delta_++delta_--delta_+delta_->tau).             (3)

The source condition controls **positive** overlap; the additional negative
overlap is a genuine new feature of this normal form but is not assumed to
strengthen the published source theorem. An arbitrary independent selector
search may be exponentially difficult; (3) is a nonuniform existence and
necessity statement, not a polynomial-time compilation procedure.

## 4. Minimum cardinality need not minimize locality

There is a three-oracle, two-graph-input counterexample to the tempting
claim that choosing separately minimum-cardinality accepting and rejecting
certificates minimizes joint collision locality.

Take the single positive u=11 and negative v=01 (bits x_1 x_0), and

    D(x,y)=(x_0 AND y_0) OR (x_1 AND y_1 AND y_2).

Give y_0 promise {11} x {01}; y_1 and y_2 each have positive side {11}
and empty negative side. The resulting CLO is robust: at positive 11 all
three oracle values are forced to one, while at negative 01 the first
oracle is forced to zero and the second term has x_1=0.

The smallest accepting set is K(11)={0}, size 1, while the unique smallest
rejecting set is Z(01)={0}. These intersect, giving locality 1. Choosing the
**larger** accepting set K(11)={1,2} makes the intersection empty, giving
locality 0 without changing D. In fact fixing y_0=0,y_1=y_2=1 then gives
the ordinary separator x_1.

Thus *support cardinality* and *cross-certificate locality* are distinct
optimization objectives, even on one-positive/one-negative antichain hard
sets. This is an explicit representational optimization example, not a
source CLIQUE lower bound or a function-level hardness result.

## 5. Finite verification

Run `python tools/verify_bidirectional_oracle.py`. The standard-library
reference checker verifies robustness by the exact least-positive and
greatest-negative monotone oracle extensions, explicitly enumerates all
positive accepting and negative rejecting certificate subsets, and checks
weighted locality using exact rational probabilities. It verifies the joint
collision identity, both overlap identities, all exception-clipping formulas
and the minimum-cardinality counterexample.

The local run checked 450 random guarded robust DAGs on two Hamming layers
plus three finite source CLIQUE guard DAGs, 6,795 two-sided clipping
constructions, 1,744 cases with both exceptional sides nonempty, and 823
strict locality reductions. All tests passed. This is finite regression
coverage of the displayed proof; no independent mathematical review or
unrestricted P-vs-NP solution is claimed.
