# A Hybrid CLO Contract and Elimination of Witness Oracles

> **Later exact natural-feasibility bound:** [NATURAL_KW_CONSISTENCY_BARRIER.md](NATURAL_KW_CONSISTENCY_BARRIER.md) proves that any negated graph-edge leaf in the cheap natural 1/0 consistency set already incurs >3/8 feasible-leaf error on the source CLIQUE distribution for n>=2k. Restricting to actual reached paths avoids the mass but can require Omega(k log n) deterministic membership communication on a matching-prefix continuation. This is a barrier to these two specific choices, not to every consistency predicate.

> **Superseding result:** [ZERO_KW_DEFECT_SCAN_BARRIER.md](ZERO_KW_DEFECT_SCAN_BARRIER.md) gives a universal linear-overhead, function-preserving zero-reached-defect wrapper, and refutes the generic hard-set-only conversion to a small robust CLO of comparable locality even when the outer circuit may be redesigned. The full CLIQUE function-specific conversion remains unproved. A useful invariant must also constrain reachability or consistency complexity.

## Status and scope

This note proves an elementary substitution theorem for the hybrid target in
`KW_DEFECT_PROGRAMMING_BARRIER.md`. It also states a sufficient DAG certificate
for robust CLO correctness. Neither theorem constructs such a certificate from
an unrestricted circuit.

The principal consequence is stronger than a locality estimate:

> A robust CLO whose oracles are monochromatic anchors and cleanup rectangles
> supported on only polynomially many positive cliques can be converted directly
> to an ordinary monotone circuit with polynomial overhead.

Anchor oracles supply a known monotone witness coordinate. Sparse positive
cleanup can be implemented by explicitly listing clique certificates. These
oracles therefore do not provide an additional source of circuit compression.

The results hold pointwise for all complete `(k-1)`-partite negative graphs,
regardless of whether their generating colorings are sampled conditionally on
being nonconstant or surjective. They use no probability assumption.

## 1. Robust CLO model

Let `U,V subseteq {0,1}^N` be monotonically separable: no `u in U` satisfies
`u <= v` for a `v in V`, where comparison is coordinatewise.

A robust CLO consists of:

- a monotone circuit `D(x,y_1,...,y_m)`;
- rectangles `R_j=U_j x V_j subseteq U x V`;
- the guarantee that **every** choice of monotone functions `f_j` with
  `f_j(U_j)=1` and `f_j(V_j)=0` makes `D(x,f_1(x),...,f_m(x))` separate `U` from
  `V` pointwise.

The quantifier over every separating interpretation is essential. Correctness
for only one favorable interpretation is insufficient for the arguments below.

### Substitution lemma

Suppose an arbitrary subset of the oracle inputs can be implemented by a shared
ordinary monotone circuit of size `T`, with each implemented function separating
its own `U_j` and `V_j`. Substitute those implementations into `D`.

The resulting robust CLO has size at most `size(D)+T`, uses only the remaining
oracle rectangles, and separates the same `U,V`.

**Proof.** Fix any admissible interpretation of the remaining oracle inputs.
Together with the chosen implementations it is an admissible interpretation of
all the original inputs. Original robustness proves correctness. The resulting
circuit is monotone because substitution composes monotone functions. Shared
subcircuits are retained as a DAG. The union of the remaining oracle rectangles
is a subset of the original union, so locality and positive-side overlap cannot
increase. QED.

## 2. Monochromatic-anchor oracles are ordinary input literals

Use the CLIQUE hard sets from `WITNESS_TEMPLATE_LOCALITY_CALCULUS.md`:

```text
U = {K_B : B subseteq [n], |B|=k},
V = {G(chi) : chi uses at most k-1 colors}.
```

For an anchor `S` of size at least two, its rectangle is

```text
U_S = {K_B : S subseteq B},
V_S = {G(chi) : chi is constant on S}.
```

Choose any two distinct vertices `a,b in S`. The ordinary graph-edge input
`x_{a,b}` equals `1` on all of `U_S` and `0` on all of `V_S`. It is therefore an
admissible monotone interpretation of that oracle.

### Anchor elimination theorem

Every robust CLO using only monochromatic-anchor rectangles yields an ordinary
monotone separator of the same size, up to the convention for counting input
nodes. Replace each anchor oracle by a single internal edge of its anchor.

This requires no bound on anchor size, locality, family size, or `A_d`. A large
anchor is already a rectangle with a known valid monotone KW output.

## 3. Sparse positive cleanup is explicitly monotone

For a positive clique `K_B`, define the monotone term

```text
M_B(x) = AND_{e in binom(B,2)} x_e.
```

It equals `1` on `K_B`. It equals `0` on every `G(chi) in V`: among the `k`
vertices of `B`, two have the same one of at most `k-1` colors, so an edge in
the term is absent.

Let `P subseteq U` contain `r` exceptional positive cliques and put

```text
M_P(x) = OR_{K_B in P} M_B(x).
```

Take `M_empty=0`. Then `M_P` is `1` on `P` and `0` on all of `V`.

Suppose every cleanup rectangle satisfies `U_j subseteq P`; its negative side
may be any `V_j subseteq V`. The **same shared** function `M_P` is admissible for
every cleanup oracle. Replacing all of them with `M_P` uses at most

```text
r * (binom(k,2)-1) + (r-1)
= r * binom(k,2) - 1
```

new fan-in-two gates when `r>=1` and `k>=2`. Thus the added size is `O(r k^2)`.
The resulting circuit has no cleanup-oracle locality or cleanup contribution to
`A_d`.

This is an existence statement with the sets in `P` hardwired. If an efficient
uniform construction is required, finding and listing `P` is a separate task.

### General form

For any monotonically separable `U,V subseteq {0,1}^N`, the term

```text
M_u(x) = AND_{i : u_i=1} x_i
```

is `1` on `u` and `0` on all of `V`; otherwise some `v` would satisfy `u<=v`.
Consequently `r` explicit positive points can be cleaned up in `O(rN)` monotone
size. Clique certificates improve the support bound from `N=binom(n,2)` to
`binom(k,2)`.

## 4. Hybrid elimination and its consequence

### Theorem

Suppose a robust size-`s` CLO separates the CLIQUE hard sets and every oracle
rectangle is either:

1. a monochromatic-anchor rectangle; or
2. a cleanup rectangle whose positive side is contained in a common set `P` of
   `r` positive cliques.

Then an ordinary monotone circuit of size `s+O(r k^2)` separates the same hard
sets.

**Proof.** Apply anchor elimination and the common `M_P` cleanup implementation,
then apply the substitution lemma. QED.

If `L(n,k)` is any valid lower bound for ordinary monotone separation of these
hard sets, the theorem gives

```text
s + O(r k^2) >= L(n,k).
```

For a superpolynomial lower-bound regime, both `s` and `r` cannot be polynomial.
This transfers a known monotone lower bound to the stated restricted hybrid
model; it does not establish an unrestricted circuit lower bound.

The hybrid target must distinguish two genuinely different cases:

- **Polynomial positive-projection cardinality:** the cleanup oracles are
  removable by this theorem. A successful representation theorem would already
  prove polynomial monotone compression directly.
- **Polynomial rectangle count with large positive sides:** the cleanup oracles
  need not have small monotone implementations. This remains a genuine CLO
  representation problem, requiring robust correctness and quantitative bounds.

A small rectangle cover is not a bound on positive-projection cardinality.
Likewise, small defect mass is not a bound on either quantity.

## 5. Why the existing path defect does not invoke the protocol-to-CLO theorem

`KW_ORIENTATION_DEFECT.md` counts errors on the single terminal selected by a
fixed deterministic descent. Krajicek's protocol definition instead supplies
consistency sets `F(u,v)`; the error event includes **any** incorrectly labelled
leaf in that set. Membership in `F` and the local strategy must both have bounded
communication complexity. See Definition 2.1 and Section 3 of the primary source
[Randomized feasible interpolation and monotone circuits with a local
oracle](https://www.karlin.mff.cuni.cz/~krajicek/rand-jml.pdf).

The circuit's natural cheap consistency condition is

```text
g in F(u,v) iff g(u)=1 and g(v)=0.
```

It includes gates that the chosen descent never visits. Alternatively, defining
`F` to be the reached path gives the desired terminal error event, but its
membership communication cost has not been bounded. Unfolding the DAG into
transcripts can be exponential. Neither issue is resolved by an error-rectangle
cover alone.

### Explicit discrepancy

Let `D` be an ordinary monotone CLIQUE circuit, fix an edge `e`, and form

```text
C = D OR (D AND NOT x_e),
```

with `D` first at the root OR. The function is unchanged. On every positive hard
input, deterministic first-true descent enters the first `D`, so path defect is
zero.

Nevertheless the natural consistency condition includes the negative leaf
`NOT x_e` on every pair with `u_e=0,v_e=1`. That rectangle has strictly positive
mass under the hard distributions. For `n=4,k=3` with uniform two-color
assignments conditioned on nonconstant colorings, its mass is exactly `2/7`.
Without that conditioning the mass is `1/4`.

This example refutes an identification of path error with natural feasible-leaf
error. It does not rule out a better normalization or consistency condition.

## 6. A sufficient rectangle certificate preserving DAG sharing

The later [robustness characterization](ROBUST_CLO_CHARACTERIZATION.md) proves
an exact criterion and makes this certificate necessary as well as sufficient
on the source CLIQUE antichains. On general hard domains it uses the upward
closure of each positive promise within `U` and the downward closure of each
negative promise within `V` at oracle leaves. These are forced-value labels;
the original rectangles still define locality and overlap.

The following precise condition is enough to prove robust correctness without
unfolding a DAG.

Let `G` be a finite acyclic circuit graph with AND/OR internal nodes, graph-input
or oracle leaves, and root `rho`. Assign sets

```text
P_a subseteq U, N_a subseteq V
```

to each node `a`. Require `P_rho=U` and `N_rho=V`.

For an OR node `a` with children `b,c`, require

```text
P_a subseteq P_b union P_c,
N_a subseteq N_b intersect N_c.
```

For an AND node, require

```text
P_a subseteq P_b intersect P_c,
N_a subseteq N_b union N_c.
```

For a graph-input leaf `x_i`, require `u_i=1` on `P_a` and `v_i=0` on `N_a`.
For an oracle leaf `y_j`, require `P_a subseteq U_j` and `N_a subseteq V_j`.
A constant-zero leaf requires `P_a` empty; a constant-one leaf requires `N_a`
empty.

### Rectangle-certificate gluing theorem

These conditions certify that the displayed DAG is a robust CLO separating
`U,V`, with exactly its displayed oracle rectangles and no increase in size.

**Proof.** Fix any admissible oracle interpretations. Induct in topological
order to show each node outputs `1` on `P_a` and `0` on `N_a`. The leaf conditions
give the base cases. At an OR node every prescribed positive is positive at at
least one child, and every prescribed negative is negative at both children.
At an AND node the dual conditions apply. The root separates `U,V`. The proof
works for every admissible interpretation and never duplicates a shared node.
QED.

The semantic set labels may be expensive to find or describe. The theorem does
not supply them from a low-defect unrestricted circuit. A cover of the terminal
error set does not by itself supply the intermediate-node conditions above.

## 7. Finite verification

Run:

```bash
python tools/verify_hybrid_clo_protocol.py
```

The dependency-free verifier checks a nontrivial `n=4,k=3` hybrid example. It:

- enumerates all positive cliques and all seven nontrivial complete bipartite
  negative graphs from the conditioned distribution;
- checks robustness using the minimum and maximum admissible monotone oracle
  interpretations and every allowed hard-input oracle-value combination;
- checks the rectangle certificate at every DAG node;
- removes the anchor and cleanup oracles and checks all 64 graph inputs against
  direct triangle detection;
- rejects an invalid oracle-leaf certificate;
- verifies the zero-path-defect versus `2/7` feasible-leaf discrepancy.

These are finite regression checks. The general substitution and gluing results
are justified by the proofs above. The unrestricted representation theorem
remains open.
