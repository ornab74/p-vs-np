# Unavoidable locality from unread graph coordinates on CLIQUE hard sets

> **Later sharp asymptotic result:** [SHARP_GRAPH_INPUT_LOCALITY_FLOOR.md](SHARP_GRAPH_INPUT_LOCALITY_FLOOR.md) optimizes the exact read-set floor over all t-edge sets for growing k<=n^(1/4): it is exp(-t*k/[n(n-1)])+o(1) uniformly for bounded t*k/[n(n-1)]. At fixed target locality tau the optimal read count with unrestricted outer size is (ln(1/tau)+o(1))*n(n-1)/k. The finite bounds below remain valid, but the earlier first-moment coefficient is asymptotically weaker.

## Status and result

This note establishes a **graph-input-support lower bound** for every robust
monotone circuit with local oracles (CLO) on the exact source CLIQUE hard
sets. It does not use a restriction on oracle count, positive overlap, or
outer circuit depth. Its input is a supplied *monotone CLO*, so it does not
settle P versus NP or imply an unrestricted Boolean circuit lower bound.

Write S for the set of **distinct ordinary graph-edge input coordinates
occurring in the reachable outer AND/OR DAG**; repeated occurrences count
once, and unused source nodes are pruned. The circuit may have arbitrarily
many oracle inputs. For any hard pair (u,v), define its oriented graph-edge
witness set

    W(u,v)={e:u_e=1, v_e=0}.

The principal structural bound is

    BOXED: mu >= Pr_{u~p,v~q}[W(u,v) intersect S is empty]. (1)

Thus every hard pair that cannot be separated by any *ordinary graph input
actually read by the outer circuit* must lie in its oracle-rectangle union.
This is a stronger, representation-aware obstruction than bounding the
number of oracle variables alone.

## 1. Unread-coordinate lemma on antichain domains

Let U,V subset {0,1}^N be nonempty **separately antichain** hard sides with
no u in U coordinatewise below v in V. Let D(x,y_1,...,y_R) be a robust
monotone CLO for U,V and promise rectangles U_j x V_j. Let S be the
set of ordinary input coordinates on which its reachable outer DAG depends
syntactically. Then

    E_S={(u,v) in U x V: u_e<=v_e for all e in S}

is contained in the union E_orig=union_j(U_j x V_j).

**Proof.** Suppose (u,v) belongs to E_S but not E_orig. Because the hard
sides are antichains, the least admissible oracle vector at u is

    lo_j(u)=1[u in U_j],

and the greatest admissible oracle vector at v is

    hi_j(v)=1[v notin V_j].

Since (u,v) lies outside every promise rectangle, for each j it is
impossible that lo_j(u)=1 and hi_j(v)=0. Therefore lo(u)<=hi(v)
coordinatewise. Also u_S<=v_S by the definition of E_S. Monotonicity of
D in its ordinary inputs that occur in the reachable DAG and in the
oracle inputs gives

    1=D(u,lo(u)) <= D(v,hi(v))=0,

a contradiction to robustness. Consequently E_S subset E_orig. Taking
the hard-pair probability proves (1). QED.

This lemma **does require separate antichains** when locality is defined
using the original, rather than the forced-closure, rectangles. For general
comparable hard inputs, the extremal oracle values include upward/downward
promise closures; see [ORACLE_CLOSURE_LOCALITY.md](ORACLE_CLOSURE_LOCALITY.md).
Applying (1) to the nonconstant-coloring negative domain without its
closure accounting would be invalid.

### Sharpness if size is unrestricted

For any chosen S there is an explicit robust CLO **using only the ordinary
graph coordinates in S** and having rectangle union *exactly* E_S.
For each u in U define the monotone guard

    g_u(x)=AND_{e in S:u_e=1} x_e,

with the empty conjunction equal to one. Give a fresh oracle y_u the
positive promise {u} and the negative promise

    V_u={v in V:g_u(v)=1}.

Take

    D_S(x,y)=OR_{u in U}(g_u(x) AND y_u).

This is a robust CLO. On positive u, its own guard and oracle are one.
On negative v, each term is zero because either g_u(v)=0 or v lies in
the promise V_u, forcing y_u(v)=0. Its rectangles are {u} x V_u and their
union equals E_S. The price is up to |U| separate oracle variables and an
outer circuit potentially exponential in the succinct input size.
Therefore (1) is an **optimal locality floor for the chosen S if outer
size is unrestricted**, not a polynomial-size representation theorem.

## 2. Exact finite-source CLIQUE bound

Let 3<=k<n, q=k-1, and N=binom(n,2). Let U be uniform over pure
k-clique graphs and V uniform over complete q-partite graphs induced by
uniform *onto* q-colorings. The hard sides are separately antichains.
Write

    F(n,q)=sum_{j=0}^q (-1)^j binom(q,j)(q-j)^n

for the number of onto q-colorings.

For any fixed graph edge e, the two samples are independent and

    Pr_U[u_e=1] = k(k-1)/(n(n-1)),
    Pr_V[v_e=0] = F(n-1,q)/F(n,q).

The second identity contracts the two equal-colored endpoints of e.
Therefore the exact probability that e is an oriented witness is

    alpha(n,k) = [k(k-1)/(n(n-1))] * [F(n-1,q)/F(n,q)].

Let t=|S|. A union bound over the t ordinary graph inputs read by D,
combined with (1), gives

    BOXED: mu >= max(0, 1-t*alpha(n,k)).                 (2)

Every onto (n-1)-coloring extends to at least q onto n-colorings,
so F(n,q)>=q F(n-1,q). Consequently

    alpha(n,k) <= k/[n(n-1)].

If mu<=tau<1, (2) forces

    t >= (1-tau)/alpha(n,k)
      >= (1-tau)*n(n-1)/k.                               (3)

In particular, locality at most 1/16 forces

    BOXED: t >= 15*n*(n-1)/(16*k).                      (4)

This lower bound holds **regardless of oracle count, oracle overlap,
outer depth, and oracle evaluation complexity**. Since t cannot exceed
the number of ordinary input source nodes, it is also a polynomial-size
outer circuit lower bound of order n^2/k. For k<=n^(1/4), this implies
an Omega(n^(7/4)) lower bound, but not a superpolynomial bound.
An unrestricted polynomial-size full-CLIQUE circuit may read all N
edge coordinates, so (4) does not attack the central open conversion.

## 3. A complementary exact unique-witness lower bound

The first-moment bound (2) becomes weak when almost every edge is read.
A different set of hard pairs supplies a strictly positive bound for
every **missing** ordinary edge input.

Fix e={a,b}. Let u be a pure K_k containing a,b, and let v be a source
onto-coloring graph that identifies a,b with one common color, while the
other k-2 clique vertices use all remaining q-1 distinct colors. Thus
inside the clique, the **only** missing negative edge is e; outside it
the negative graph may have any cross edges.
The pair has exactly one oriented witness, namely e.

For each such positive clique there are exactly

    q! * q^(n-k)

onto colorings with this property: assign a bijection from the q color
names to the q groups {a,b}, {c_1},...,{c_(k-2)} and color all outside
vertices arbitrarily. All q colors are used inside the positive clique.
Therefore

    beta(n,k) = [k(k-1)/(n(n-1))]
                * [q! * q^(n-k) / F(n,q)]               (5)

is the exact probability that a **fixed edge e is the unique oriented
witness** of a uniformly sampled source pair.

These unique-witness events are disjoint for distinct edges. Every event
with its sole witness outside S lies inside E_S. Thus

    BOXED: mu >= (N-t)*beta(n,k).                        (6)

Combining the two independently proved bounds yields

    BOXED: mu >= max(0,1-t*alpha(n,k),(N-t)*beta(n,k)).(7)

For t=N, (6) gives zero as it should. For t=N-1 it gives
mu>=beta(n,k)>0. In particular, **zero locality forces the reachable
outer DAG to read every one of the N graph edges**, even with an
unlimited number of formal local oracles. This deterministic necessity
also follows directly by exhibiting a unique-witness pair for each
missing edge and applying the antichain lemma.

Neither alpha nor beta is asserted to give a sharp bound for every
finite *t*: the exact optimal value depends on the geometry of the
selected edge set S. The unconditional sharpness in Section 1 is about
the exact event Pr[E_S] for a *fixed* S, with unconstrained size.

## 4. Connection to simultaneous oracle certificates

[Bidirectional oracle certificates](BIDIRECTIONAL_ORACLE_CERTIFICATES.md)
show that, after selecting arbitrary sufficient positive supports K(u)
and negative rejecting supports Z(v), the same D remains robust with
locality

    nu=Pr[K(u) intersect Z(v) !=empty].

The antichain unread-coordinate lemma applies to **every** such choice:

    Pr[K(u) intersect Z(v) !=empty] >= Pr[E_S].

Thus the burden of an unread graph pair cannot be eliminated simply by
choosing better oracle support certificates. On the CLIQUE source measures,
the explicit lower bounds (2), (6) and (7) hold for every joint selector.
This is a direct input-support obstruction, independent of the source
sunflower approximation theorem and the disputed 2018/2019 A_d exponent.

## 5. Finite verification

Run `python tools/verify_graph_input_locality.py`. The standard-library
checker enumerates source pure cliques and surjective-coloring negative
graphs. It independently counts every edge's witness probability and every
edge's unique-witness probability and compares them to exact rational
expressions (5) and alpha. It then checks (7) for many selected edge sets,
including every possible set on n=4,5, and constructs explicit singleton
positive oracle guards whose rectangle union **achieves equality in (1)**.

The local run covers 82,508 source hard pairs, 2,097 selected edge sets,
400 further constructed robust guard-CLO cases, and all missing-edge
zero-locality regressions at n=4,k=3. All checks pass. These are finite
regressions supporting the formulas, not proofs of asymptotic claims.
The general conclusions follow from the displayed arguments and exact
source counting. No independent mathematical peer review is claimed.

## 6. What is still open

There is still no construction of a polynomial-size robust monotone CLO
with the required locality and overlap parameters from an unrestricted
polynomial-size Boolean circuit computing the **full** CLIQUE function.
The input-support lower bound is polynomial, and source graphs have
N=binom(n,2) available edge coordinates. A successful unrestricted route
must control much more than which edge sources the outer DAG reads.
