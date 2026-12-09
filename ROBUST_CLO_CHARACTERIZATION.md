# Exact Robustness and Complete Finite Certificates for a Supplied CLO

## Status, credit, and scope

This note gives a necessary and sufficient robustness test for an explicitly
supplied monotone circuit with local oracles (CLO). It also makes the local DAG
certificate in Section 6 of `HYBRID_CLO_PROTOCOL_CONTRACT.md` complete: on general
hard domains, oracle-leaf guarantees must include their forced monotone closures;
on the source's surjective CLIQUE domains, the original literal promise sets
already suffice.

The extremal-interpretation idea is standard. In particular, Krajicek and
Oliveira, [*On monotone circuits with local oracles and clique lower bounds*,
Section 2, Claims 1--2](https://arxiv.org/html/1704.06241v3#S2), already establish
the antichain property and a single worst-case interpretation for their CLIQUE
domains. The general closure formulation, local-certificate equivalence, and
executable countermodels below are a self-contained formalization of that
principle for this repository, not a claimed new circuit lower bound.

**What is settled:** whether a given finite monotone DAG with given oracle
promises is robust, with either a checkable certificate or an explicit failing
input and admissible total monotone oracle functions.

**What is not supplied:** a procedure constructing small robust CLOs from
unrestricted circuits, a bound on the locality or overlap of an unknown
representation, or a polynomial algorithm in `n` for enumerating the CLIQUE hard
sets. The unrestricted representation steps remain open.

Two later applications use this exact criterion:
[ORACLE_FIXING_SIMULATION.md](ORACLE_FIXING_SIMULATION.md) constructs an
ordinary monotone approximation by fixing oracle sources, and
[ORACLE_FIXING_EXACT_CLEANUP.md](ORACLE_FIXING_EXACT_CLEANUP.md) repairs the
result exactly with an explicit gate-cost budget. Both start with a supplied
robust CLO; neither constructs one from an unrestricted circuit.

## 1. Model and admissibility

Let `U,V subseteq {0,1}^N` be finite hard sets with

```text
no u in U and v in V satisfy u <= v,
```

where `<=` is coordinatewise order. This is precisely the condition for some
monotone Boolean function to separate `U` from `V`. The two hard sides may have
comparable elements internally; a negative point may also lie below a positive
point.

For each oracle input `y_j`, specify a rectangle

```text
R_j = U_j x V_j,  U_j subseteq U,  V_j subseteq V.
```

An admissible oracle is a total monotone Boolean function `f_j` on the cube with
`f_j(U_j)=1` and `f_j(V_j)=0`. Empty promise sides are allowed. The no-`u<=v`
condition ensures every rectangle has at least one admissible interpretation.

Let `D(x,y_1,...,y_m)` be a supplied finite AND/OR DAG, allowing ordinary input
leaves and constants. Robustness means

```text
for every admissible sequence (f_1,...,f_m):
    D(u,f_1(u),...,f_m(u)) = 1 for every u in U;
    D(v,f_1(v),...,f_m(v)) = 0 for every v in V.
```

Each oracle is constrained only by its own monotonicity and promises. Additional
cross-oracle constraints, such as requiring distinct oracle variables to encode
correlated objects, would define a different model and are not assumed here.
Repeated uses of the same oracle variable in the DAG refer to the same function.

### Partial and total monotone interpretations are equivalent here

The source permits monotone oracles defined only on `A=U union V`. Every such
partial function `f` extends to a total monotone function by

```text
F(x) = OR_{a in A : f(a)=1} [a <= x].
```

This equals `f` on `A`: a point labeled zero cannot lie above a point labeled one
without violating partial monotonicity. Conversely, restricting a total
monotone function to `A` preserves monotonicity. Thus requiring total oracle
countermodels neither changes the robust model nor weakens the test.

## 2. The least and greatest admissible oracles

For each rectangle define total Boolean functions

```text
lo_j(x) = OR_{a in U_j} [a <= x],
hi_j(x) = AND_{b in V_j} [x not<= b].
```

The empty OR is `0`; the empty AND is `1`. Equivalently, `lo_j` is the indicator
of the upward closure of `U_j`, and `hi_j` is the complement of the downward
closure of `V_j`.

### Extremal lemma

Both `lo_j` and `hi_j` are admissible total monotone functions, and every
admissible `f_j` satisfies

```text
lo_j(x) <= f_j(x) <= hi_j(x) for every x in {0,1}^N.
```

**Proof.** Upward closure is monotone. For the upper function, if `x<=x'` and
`hi_j(x)=1`, then `x'<=b` is impossible for every `b in V_j`, since it would imply
`x<=b`; hence `hi_j(x')=1`.

Every `a in U_j` witnesses `lo_j(a)=1`, and every `b in V_j` forces
`hi_j(b)=0`. The other two promise conditions follow from the absence of a pair
`a in U_j,b in V_j` with `a<=b`.

If `lo_j(x)=1`, then some `a in U_j` satisfies `a<=x`, so monotonicity gives
`f_j(x)=1`. If `hi_j(x)=0`, then `x<=b` for some `b in V_j`, so monotonicity gives
`f_j(x)=0`. These are exactly the claimed inequalities. QED.

The functions can be represented by their generating sets, without writing down
their `2^N`-entry truth tables. The complete sequence of least functions is
admissible, as is the complete sequence of greatest functions.

## 3. Exact robustness theorem and countermodels

Write `lo(x)=(lo_1(x),...,lo_m(x))` and similarly for `hi(x)`.

### Theorem

The supplied CLO is robust if and only if

```text
D(u,lo(u)) = 1  for every u in U,
D(v,hi(v)) = 0  for every v in V.
```

**Proof.** Necessity follows by choosing the admissible sequence consisting of
all least functions, and then the admissible sequence of all greatest functions.
For sufficiency, fix any admissible sequence `f`. Monotonicity of the outer
circuit in its oracle inputs gives, for every fixed `x`,

```text
D(x,lo(x)) <= D(x,f(x)) <= D(x,hi(x)).
```

The left inequality proves correctness on `U`; the right proves correctness on
`V`. The same sequence `f` was arbitrary, so this proves robustness. QED.

### Explicit failure witness

If a positive point `u` fails the first test, return `u` and the total functions
`f_j=lo_j` for every oracle. This admissible interpretation produces output zero
on that point. If a negative point `v` fails the second test, return `v` and the
total functions `f_j=hi_j`; they produce output one.

This supplies globally consistent monotone oracle functions. An arbitrary
assignment of oracle bits at one point, without proving extension to admissible
functions, would not be a sufficient countermodel. Here the functions are
explicit and compact, and their values at every other point are determined too.

The theorem relies on monotonicity in the oracle inputs. A circuit containing
negations of oracle variables does not satisfy the sandwich argument. The
checker rejects nonmonotone gates and cyclic or malformed DAGs.

## 4. A complete local DAG certificate

For each DAG node `a`, let `D_a` be the subcircuit with that node as output. Define
the canonical labels

```text
P_a = {u in U : D_a(u,lo(u))=1},
N_a = {v in V : D_a(v,hi(v))=0}.
```

These are exactly the hard inputs on which the node is forced to output one or
zero under every admissible interpretation. The equivalence follows from the
extremal lemma and from admissibility of the two extremal sequences themselves.
All labels are computed on the original shared DAG; no tree unfolding occurs.

For an OR node with children `b,c`, the canonical labels satisfy

```text
P_a = P_b union P_c,
N_a = N_b intersect N_c.
```

For an AND node they satisfy

```text
P_a = P_b intersect P_c,
N_a = N_b union N_c.
```

At an ordinary input leaf `x_i`, the labels are the positive points with
`u_i=1` and the negative points with `v_i=0`. Constants have the evident labels.
At an oracle leaf `y_j`, the exact forced guarantees are

```text
P_a = {u in U : exists p in U_j with p <= u},
N_a = {v in V : exists q in V_j with v <= q}.
```

Thus the positive promise is closed upward **within `U`**, while the negative
promise is closed downward **within `V`**.

### Certificate equivalence

An arbitrary collection of labels `P_a subseteq U,N_a subseteq V` is a valid
local certificate if the root has `P_root=U,N_root=V`, if each leaf's labels are
subsets of its forced guarantees above, and if each internal node satisfies the
corresponding recurrences with `subseteq` in place of `=`.

Such a certificate exists if and only if the supplied CLO is robust.

**Proof.** Soundness is induction in topological order for an arbitrary
admissible oracle interpretation. An OR node is one wherever either child is
certified one and zero wherever both children are certified zero; an AND node
has the dual rule. The root gives separation. For completeness, if the CLO is
robust, the canonical labels satisfy all equalities and have full root labels
by the exact robustness theorem. QED.

This is a semantic finite certificate. Its sets need not have short symbolic
descriptions. Completeness does not assert that a succinct certificate or a
small circuit can be found efficiently from an unrestricted circuit.

### Why literal-only promises can be incomplete

Section 6 of `HYBRID_CLO_PROTOCOL_CONTRACT.md` uses the sufficient leaf conditions
`P_a subseteq U_j` and `N_a subseteq V_j`. Consider the supplied one-leaf circuit
`D=y_1` with two-bit inputs:

| Hard sets | Oracle promises | Forced guarantee missing from literal labels |
| --- | --- | --- |
| `U={01,11}`, `V={00}` | `U_1={01}`, `V_1={00}` | Every admissible oracle also accepts `11`. |
| `U={11}`, `V={00,01}` | `U_1={11}`, `V_1={01}` | Every admissible oracle also rejects `00`. |

Both circuits are robust, but their root cannot have full labels under the
literal-only rule. The closure rule certifies both.

The closures are logical guarantees used in the certificate. **Keep the original
rectangles for locality and overlap calculations.** Replacing `U_j x V_j` by the
product of its closures can enlarge its measured union and positive overlap,
even though it does not change the admissible monotone oracle functions. The
checker never rewrites the supplied rectangles.

## 5. Completeness on the surjective CLIQUE hard domain

Take `3<=k<n`, `N=binom(n,2)`, positive inputs `U_{n,k}={K_B:|B|=k}`, and negative
inputs `V_{n,k}` consisting of complete graphs with exactly `k-1` nonempty parts.
These are the source's hard sets, equivalently generated by surjective
`(k-1)`-colorings.

Each hard side is an antichain under edge inclusion:

- Two distinct positive cliques have the same number of edges and cannot contain
  one another.
- If one complete `(k-1)`-partite graph is contained in another, the partition of
  the latter refines that of the former. Equal numbers of nonempty parts force
  equality of the partitions and graphs.

Consequently, within either hard side, upward or downward closure adds no point
to any subset. The exact oracle-leaf guarantees are therefore just

```text
P_a = U_j,  N_a = V_j.
```

**Corollary.** On these surjective CLIQUE hard sets, the local certificate of
Section 6 of `HYBRID_CLO_PROTOCOL_CONTRACT.md` is both necessary and sufficient
for robustness of a supplied monotone DAG. Its original literal leaf conditions
need no relaxation.

This corollary applies to the stated surjective domain. The earlier contract
also discusses negatives generated by colorings using *at most* `k-1` colors.
That larger domain need not be an antichain: splitting a nonempty color class
adds edges. The closure version is the generally valid complete certificate
there. A distribution-conditioning estimate by itself does not remove this
domain distinction.

### The source's single worst-case interpretation

For these source hard sets, the entire union `U union V` is an antichain. A
positive clique cannot lie below a negative graph because the latter has clique
number `k-1`. Conversely, every vertex of a complete graph with at least two
nonempty parts has an incident edge, whereas a pure `k`-clique has isolated
vertices outside its support since `n>k`. A negative graph therefore cannot lie
below a positive clique.

Define on this domain

```text
f*_j(x) = 1 if x in U_j union (V minus V_j), and 0 otherwise.
```

The antichain property makes this partial function monotone, and upward closure
extends it to a total monotone function. On `U` it agrees with `lo_j`; on `V` it
agrees with `hi_j`. Thus a single sequence `F*` simultaneously performs both
tests and reproduces any failure at the same input. This is precisely the
extremal mechanism credited to the source's Claims 1--2 above.

On arbitrary domains there need not be one total interpretation that combines
all the positive minima and negative maxima. For example, with one-bit hard
sets `U={1},V={0}` and an oracle having two empty promise sides, this would require
the oracle to be zero at `1` and one at `0`, contradicting monotonicity. The two
admissible extremal sequences in Section 3 remain valid in this case. Separate
internal antichains suffice for literal-certificate completeness; the stronger
union-antichain property explains the source's single combined `F*`.

## 6. Reusable finite checker and complexity

`tools/verify_robust_clo.py` supplies a standard-library Python API:

- `Circuit`, `Node`, and `Rectangle` represent the supplied topologically ordered
  AND/OR DAG and its explicit promise sets. Inputs are integers encoding bit
  vectors; coordinate `i` is bit `i`.
- `audit(circuit, U, V, rectangles)` returns an `AuditResult` with a Boolean
  `robust`, the canonical labels, and an optional `Failure`.
- `check_certificate(circuit, U, V, rectangles, labels)` checks a proposed local
  certificate using the closure leaf conditions. Passing `literal_promises=True`
  selects the earlier sufficient rule.
- `failure.countermodel(rectangles)` returns callable total `ExtremalOracle`
  functions for the same rectangles, so the reported failure can be reproduced
  and the oracle promises can be checked independently.

The checker rejects nonseparable hard sets, promises outside their hard sets,
invalid variable references, nonmonotone gates, invalid roots, and nodes that
are not in topological order. Public validation raises `ValueError`; it does
not depend on Python's optional `assert` checks. Inconsistent specifications
are rejected rather than accepted through an empty universal quantifier.

Let `h=|U|+|V|`, `L=sum_j(|U_j|+|V_j|)`, `m` be the number of oracle inputs, and
`s` the number of DAG nodes. A direct implementation tests all required
comparabilities and evaluates the DAG once per hard point. A conservative
bound, counting each comparison of `N`-bit strings as `O(N)`, is

```text
O(N (|U||V| + hL) + h(m+s))
```

plus ordinary set bookkeeping; labels occupy `O(hs)` incidences. The checker
uses the supplied rectangle lists as compact descriptions of countermodel
functions. It never enumerates all global oracle truth tables during ordinary
`audit` calls.

This is polynomial in the **explicit finite input**. The CLIQUE hard domains
and oracle promise sets can themselves be exponentially large in a succinct
description. The test is therefore not a polynomial-time algorithm for solving
CLIQUE, searching for a small CLO, or constructing an unrestricted
representation.

## 7. Exhaustive checks and their scope

Run

```sh
python3 tools/verify_robust_clo.py
```

The executable includes independent brute-force checks over complete global
monotone oracle functions on the two-bit cube, whose six such functions are
generated directly from full truth tables. It compares this global universal
quantifier with the compact extremal checker:

| Check family | Cases | Robust cases |
| --- | ---: | ---: |
| Every nonempty monotonically separable two-bit hard-set pair, every single-oracle rectangle, and every monotone outer function of two input bits plus one oracle bit | 3,440 | 869 |
| `U={01,10}, V={00}`, every ordered pair of oracle rectangles, and every monotone outer function of two input bits plus two oracle bits | 10,752 | 2,087 |

The first family covers all 21 eligible hard-set pairs. Outer circuits are
test-only monotone DNFs constructed from all 20 three-variable or all 168
four-variable monotone truth tables. This exhaustive test-fixture construction
has exponential cost and is not a circuit-synthesis result.

For every robust case, the checker validates its canonical local certificate.
For every failing case, the test independently checks the returned total
functions for monotonicity on the whole two-bit cube, verifies every oracle
promise, reproduces the failure, and rejects the incomplete root certificate.
Additional regressions check both closure examples, a false oracle-leaf claim
inside a correct circuit, a nonmonotone circuit, and a cyclic circuit.

Finally, for `n=4,k=3`, the test enumerates all four positive cliques, all seven
surjective bipartite negative graphs, and all `2^(4+7)=2,048` possible oracle
rectangles. It checks the antichain property, equality of closure and literal
leaf guarantees, and extension of the source's `F*` to a total monotone function
with the required extremal values on every hard input.

All 14,192 global-oracle comparisons and all 2,048 CLIQUE rectangle checks pass.
These finite tests check the implementation and expose several plausible
certificate mistakes. The all-dimensions justification is the mathematical
proof in Sections 2--5; the tests do not independently establish the open
unrestricted representation theorem.
