# Oracle frontier abstraction and mixed-gate certificate budgets

> **Subsequent approximation direction:** [UNIFORM_GUARDED_SUNFLOWER_APPROXIMATION.md](UNIFORM_GUARDED_SUNFLOWER_APPROXIMATION.md) gives uniform-in-oracle-assignment directional errors when the distinct guarded coefficient groups have bounded width. Small source CLOs of locality <=1/16 must have superpolynomial width in this scheme. Exact mixed-product and adaptive-fixing counterexamples explain why small DAG size and small per-fixing errors cannot supply the bound automatically.

## Status and scope

This note gives an exact abstraction theorem for a **supplied robust
monotone circuit with local oracles (CLO)**, and applies the previously
proved positive-profile and negative-rejection-saturation inequalities
to its remaining graph/oracle interface.

The special case of absorbing pure monotone computations of oracle
variables into new local oracles is already implicit in the
AND/OR promise-composition identities in Krajicek--Oliveira,
arXiv:1704.06241v3, Section 3, Lemma 1
(https://arxiv.org/html/1704.06241v3#S3).
Here we state the shared-DAG cut operation, its extra locality when
the abstracted regions read graph variables, and four quantitative
syntactic budgets derived from the existing source-distribution
theorems. No priority claim for the elementary abstraction principle
is made.

This does not derive a robust CLO from an unrestricted Boolean
circuit and does not solve P versus NP.

## 1. Setting and gate values

Let U,V be finite nonempty separately antichain hard sides in
{0,1}^N, with no u in U, v in V such that u<=v coordinatewise.
Let D be a binary monotone AND/OR DAG of source-inclusive size s,
with ordinary graph inputs, constants, and oracle sources y_j
having promises U_j x V_j. First prune nodes not reaching the root;
count distinct used oracle variables. Write

    E = union_j (U_j x V_j),     mu = Pr[E].

For arbitrary product measures on U,V define the extremal oracle
vectors

    lo_j(u) = 1[u in U_j],
    hi_j(v) = 1[v notin V_j].

The separately antichain hypothesis makes these the respective
least and greatest admissible values. Robustness gives root values
1 at (u,lo(u)) and 0 at (v,hi(v)).

For every original gate g let L_g(u) be its value at (u,lo(u)),
and H_g(v) its value at (v,hi(v)). Let S_g be the set of ordinary
input coordinates with a directed path to g, including g itself
if it is an ordinary input source. These are syntactic supports;
semantic dependence can be smaller.

## 2. Arbitrary cut abstraction

Fix a set F of gates, called a proposed frontier. Traverse the
original DAG backwards from its output, stopping whenever an
element of F is encountered. Let F_active be the encountered
frontier gates. Replace each of them by a fresh independent oracle
source z_g with promise

    A_g x B_g,
    A_g = {u in U : L_g(u)=1},
    B_g = {v in V : H_g(v)=0}.

Retain all other encountered gates and all original oracle sources
encountered without stopping. Preserve sharing: a gate is replaced
once even if it has several parents. Remove the unencountered nodes.
The frontier is fixed independently of the hard pair (u,v).

Let D_F be this new outer circuit, E_F its new oracle union, R_F
the number of distinct used oracle variables, and R_ret the number
of distinct retained original oracle variables. Set

    S(F) = union_{g in F_active} S_g,
    W(S) = {(u,v): exists i in S with u_i=1 and v_i=0}.

**Theorem 1 (robust frontier abstraction).** D_F is robust on
the original hard sides. Its size is at most s,

    R_F = |F_active| + R_ret,
    E_F subseteq E union W(S(F)),
    BOXED: mu_F <= mu + Pr[W(S(F)) \ E].             (1)

The exact new locality is obtained by taking the union of the
retained old rectangles and the displayed A_g x B_g. Equation
(1) is an upper bound, not in general equality.

**Proof.** All new promises are feasible because they are subsets
of the original monotonically separable hard sides. For example,
the upward closure of A_g is an admissible total monotone oracle.

Fix u and any admissible interpretation of all new and retained
oracles. At every frontier source z_g its value is at least L_g(u):
if L_g(u)=1 the new promise forces one, and otherwise the assertion
is automatic. The same comparison holds at every retained
original oracle source by its old promise. Ordinary inputs and
constants retain their old values. Induction along the retained
DAG gives values at least the corresponding original L_g(u);
hence the new root accepts. For v the same argument reverses the
inequality, comparing each source and gate to H_g(v), so the
new root rejects. The comparisons do not require different new
oracles to agree on any unpromised inputs. This proves robustness
even under independent adversarial interpretations.

There is at most one new node corresponding to each encountered
old node, and no new connective gate is needed. This proves the
size and oracle-count statements.

Now take (u,v) outside E. For each old oracle j, it cannot happen
that lo_j(u)=1 and hi_j(v)=0, because that is exactly membership
in U_j x V_j. Hence lo(u)<=hi(v). If (u,v) also lies outside
W(S(F)), then u_i<=v_i on every ordinary input coordinate used by
each abstracted gate. Monotonicity of its entire original
subcircuit gives L_g(u)<=H_g(v). Such a pair is in none of the
new rectangles A_g x B_g, and it is in none of the retained old
rectangles. Thus E_F subseteq E union W(S(F)). Taking probability
proves (1). QED.

### Complete oracle-to-output cuts

If F meets every directed path from an original oracle source to
the output, the backwards walk cannot reach an unabstracted
original oracle source. In this case R_ret=0 and R_F<=|F|.
A frontier may include comparable gates in the DAG: only the
encountered ones become new sources. The bound does not require
a layered circuit or formula.

### Pure-oracle frontier

Call a gate oracle-only if it has at least one oracle ancestor
source and no ordinary input ancestor source. Let F_pure be all
oracle-only gates with an outgoing edge to a reachable gate that
is not oracle-only, together with the root if the root is
oracle-only. This is a complete oracle-to-output cut and
S(F_pure) is empty. Thus

    BOXED: s_F<=s,   R_F<=|F_pure|,   E_F subseteq E.

Furthermore no retained internal gate of D_F depends on new
oracle inputs alone. Every retained internal gate that depends
on an oracle also has an ordinary input ancestor: if an original
gate had ordinary ancestors, no path from those inputs to it
could pass through a pure-oracle cut gate. The pure-oracle
abstraction therefore leaves only graph-aware oracle-dependent
internal gates. We call these mixed gates below.

### Necessity of the graph-witness spill term

Take U={001,010}, V={100}, D=(x_0 AND 1) OR y_0 and the single
promise {010} x {100}. The circuit is robust and uniform locality
is 1/2. Abstract g=x_0 AND 1 but retain y_0. Its new rectangle is
{001} x {100}, so the new locality is 1. The additional mass is
exactly Pr[W({0}) \ E]=1/2. Thus a graph-aware abstraction need
not preserve the old locality. Merely naming a small number of
gate outputs is not by itself a valid low-locality compression.

## 3. Source cut-width lower bound

Specialize to the pure-clique versus onto-(k-1)-partite source
hard sets and product measure. For any graph edge i, the probability
that it is an oriented witness is

    alpha(n,k) = [k(k-1)/(n(n-1))] *
                 [Onto(n-1,k-1)/Onto(n,k-1)]
               <= k/[n(n-1)].

The formula and the last inequality were proved in
[GRAPH_INPUT_LOCALITY_FLOOR.md](GRAPH_INPUT_LOCALITY_FLOOR.md).
By (1) and the union bound, a complete oracle-to-output cut whose
active cones collectively read t distinct graph coordinates satisfies

    mu_F <= mu+t*alpha(n,k).

In particular if mu<=1/32, the sufficient condition
t<=n(n-1)/(32k) gives mu_F<=1/16.

Fix a>=0 and 0<xi<3/8. For growing k<=n^(1/4) and sufficiently
large n, suppose D has size s<=n^a and F is a complete cut with

    mu+t*alpha(n,k)<=1/16.

By the negative-profile theorem of
[NEGATIVE_REJECTION_SATURATION.md](NEGATIVE_REJECTION_SATURATION.md),
at least (3/8)*2^(n^xi/4) different rejecting-support labels are
needed to cover half the negative probability for D_F. With R_F
oracle variables there are at most 2^R_F labels. Therefore

    BOXED: |F| >= R_F >= n^xi/4 + log_2(3/8).         (2)

In particular (2) applies to F_pure whenever mu<=1/16, even if
the original pure-oracle preprocessing has arbitrarily many
gates subject to the total polynomial-size hypothesis. It also
applies to a general mixed cut with the stated graph-support
budget. No positive- or negative-overlap restriction is needed.

An explicit finite alternative in the source-size regime of
Section 2 of NEGATIVE_REJECTION_SATURATION.md uses the exponent
n^(3/16)/4 instead of n^xi/4. This follows by exactly the same
count with its explicit saturation threshold.

Equation (2) is a necessary interface-width condition, not a
lower bound on the original circuit without the cut/locality
hypotheses. It cannot be used to assert that all small arbitrary
circuits admit such cuts.

## 4. Syntactic certificate choice and branching budgets

We now use any pruned supplied robust CLO C (in particular D_F).
Let R be its number of used oracle variables. A gate is
oracle-dependent if some oracle source has a path to it. Define
four counts of distinct reachable internal gates:

    O = number of oracle-dependent OR gates,
    A = number of oracle-dependent AND gates,
    O2 = number of OR gates with both children oracle-dependent,
    A2 = number of AND gates with both children oracle-dependent.

The last two counts are at most O and A respectively. A repeated
child can be counted twice for the test defining O2/A2, which
only makes the resulting upper bound weaker.

**Theorem 2 (certificate budgets).** There are deterministic
sufficient accepting and rejecting oracle selectors K(u),Z(v)
for the original promises of C satisfying

    |K(u)| <= A2+1,      #realized K labels <= 2^O,
    |Z(v)| <= O2+1,      #realized Z labels <= 2^A.       (3)

The bounds concern the shared DAG, not its unfolded formula.

**Proof.** At a positive u evaluate the entire circuit at its
least admissible vector. Starting at its true root, recursively
visit both children of an AND gate, the first true child of an OR
gate, and stop at any gate with no oracle dependencies. At an
oracle input collect its index. Ordinary inputs in this
procedure are fixed to u, so every visited graph-only true gate
needs no oracle constraints. Reuse the same selected child
whenever a shared OR gate is revisited. Every collected oracle
has least value one, hence is forced by the positive promise.
Induction over the selected proof DAG proves acceptance when
just those collected indices are set to one and every other
oracle is set to zero. This is a sufficient accepting selector.

The selected proof DAG contains at most A2 vertices with two
outgoing edges to oracle-dependent children; all other internal
vertices have at most one such outgoing edge. Treat terminal
nodes with no outgoing selected edge as sinks (a sink need not
be an oracle). In any nonempty rooted reachable DAG with
outdegrees at most two, the number of sinks is at most one plus
the number of vertices with two outgoing edges: the number of
edges is at least the number of vertices minus one, and summing
outdegrees yields the asserted inequality. Duplicate selected
edges can be merged, which cannot increase the number of
collected sources. Thus the number of distinct collected oracle
indices is at most A2+1. If the proof stops at the root with no
oracle dependencies, the support is empty.

For the label count, record a child-choice bit at every
oracle-dependent OR gate (default to zero if that gate is false
or irrelevant on the current input). The recorded choices and
the fixed circuit topology determine all recursively selected
oracle leaves, stopping exactly at structurally graph-only
nodes. There are at most 2^O possible bit vectors, and hence at
most that many realized accepting labels.

At a negative v, start at the false root evaluated at its
greatest admissible vector. At OR visit both children, at AND
choose the first false child, stop at oracle-independent gates,
and collect the indices of the visited oracle zeros. Fixing
these to zero and all other oracle variables to one preserves
rejection by the same induction. Branching now occurs at OR
gates with both children oracle-dependent, and the choice
vectors are indexed by oracle-dependent AND gates. This proves
the negative half of (3). QED.

## 5. Source mixed-gate lower bounds

In the source regime n>=2^256, 5<=k<=n^(1/4),
ell=floor(sqrt(k)), locality<=1/16, and s<=n^(ell/16),
the positive mass theorem
[POSITIVE_PROFILE_MASS_BOUND.md](POSITIVE_PROFILE_MASS_BOUND.md)
gives at least (3/4)*n^(ell/16+3/4) realized accepting labels for
**every** selector.

In the additional fixed-polynomial-size, growing-k setting of
Section 3, the negative saturation theorem gives at least
(3/8)*2^(n^xi/4) realized rejecting labels. Define

    Hplus  = (ell/16+3/4)*log_2(n)+log_2(3/4),
    Hminus = n^xi/4+log_2(3/8).

These are lower bounds on log_2 of the respective numbers of
labels, not definitions of Shannon entropy. Combining them with
(3) and the elementary support count
sum_{i<=d} binom(R,i) <= (R+1)^d gives

    BOXED: O >= Hplus,        A >= Hminus,
           (A2+1) log_2(R+1) >= Hplus,
           (O2+1) log_2(R+1) >= Hminus.                (4)

The support-count inequality pads an increasing index sequence
to length d with a dummy index; for d>R it remains an upper
bound. If R=0 the nonzero right-hand sides already contradict
(4); no division by log_2(1) is needed.

After the pure-oracle frontier abstraction, all four counts in
(4) concern mixed gates, regardless of the amount of pure
oracle preprocessing. Since R<=s<=n^a, the last two inequalities
force at least Omega_a(sqrt(k)) mixed AND branching gates and
Omega_a(n^xi/log n) mixed OR branching gates, up to additive
constants. The first two inequalities independently require
Omega(sqrt(k) log n) mixed OR choice gates and Omega(n^xi)
mixed AND choice gates.

This strengthens a raw oracle-overlap condition to a set of
necessary structural budgets after a locality-preserving
normalization. It does not establish a superpolynomial size
bound for arbitrary robust CLOs: circuits may have sufficiently
many mixed gates and broad graph-aware cuts. Neither the
unrestricted full-function conversion nor the central P-versus-NP
obligation is discharged.

## 6. Finite verification

Run tools/verify_oracle_frontier_and_profile_barrier.py.
The first part constructs actual robust shared DAGs on disjoint
Hamming-layer hard sets, replaces active frontier nodes by
independent promise oracles, and checks robustness, node counts,
the exact pair-relation containment, and extremal comparisons
at every retained gate. It tests the pure-oracle frontier and the
sharp-spill example. The checker also builds actual accepting
and rejecting selectors, verifies each constant-fixed certificate,
and checks the four choice/branching inequalities.

The completed local execution checked 1,200 cuts, 829 complete
cuts, 201 pure frontiers, 492 locality expansions and 802
oracle-count reductions; 9,600 hard-input certificates; and
the exact non-root graph-witness spill fixture. Pure-frontier
counts can include duplicate cut choices in a fixture. The
second part of the same script verifies the independent profile
compatibility construction in
[JOINT_CERTIFICATE_CONSTRAINTS_BARRIER.md](JOINT_CERTIFICATE_CONSTRAINTS_BARRIER.md).

These finite checks support the implementations; the general
statements follow from the arguments above. No independent
external mathematical review is claimed.
