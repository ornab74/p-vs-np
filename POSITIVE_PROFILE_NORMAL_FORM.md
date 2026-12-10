# Positive-Profile Normal Form for Supplied Robust CLOs

A robust monotone circuit with local oracles on separately antichain hard sides
can be converted to a robust CLO whose positive oracle sides partition the
positive hard set. The new rectangle union is contained **pointwise** in the
original union. The circuit cost is proportional to the number of positive
oracle-membership profiles actually realized by hard inputs.

If the supplied circuit has source-inclusive size `s`, and `M` profiles remain
after removing unused oracle inputs, the resulting size is at most

\[
M(s+3)-1.
\]

Thus this conversion preserves locality and obtains condition `A_1`, but its
size need not be polynomial. Applied to the published CLIQUE hard distribution,
it gives a necessary profile-count lower bound for any small robust CLO. It
does not construct a robust CLO from an unrestricted circuit.

## 1. Assumptions and conventions

Let `U,V` be nonempty finite subsets of the Boolean cube. Assume:

1. **Monotone separability:** no `u in U` is coordinatewise below any `v in V`.
2. **Separate antichains:** distinct points within `U` are incomparable, and
   distinct points within `V` are incomparable. Comparisons from `V` to `U`
   are permitted.
3. `D(x,y_1,...,y_R)` is a supplied binary monotone DAG with constants and
   ordinary/oracle sources. Its oracle promises are `U_j x V_j`, with
   `U_j subseteq U` and `V_j subseteq V`.
4. For every independent family of total monotone functions `f_j` satisfying
   `f_j(U_j)=1` and `f_j(V_j)=0`, the composition `D(x,f(x))` accepts all of `U`
   and rejects all of `V`.

The last condition is **robust correctness**. Monotone oracle functions defined
only on the finite hard domain give the same condition: upward closure extends
every such function to the entire cube while preserving its hard-domain
values. The exact finite characterization is developed in
[ROBUST_CLO_CHARACTERIZATION.md](ROBUST_CLO_CHARACTERIZATION.md).

Let `p,q` be probability measures on `U,V`, respectively, and write

\[
\Gamma=\bigcup_{j=1}^{R} U_j\times V_j,
\qquad \mu=(p\times q)(\Gamma).
\]

All locality identities below also hold for arbitrary nonnegative finite
rational masses. No renormalization is implicit. Robustness is required even
at points assigned zero mass.

Size counts all nodes, including input, constant, and oracle sources. Repeated
source labels can be merged without increasing size. Internal sharing is
allowed: this is a DAG construction, not an unfolding into a formula.

### Remove unused oracle inputs first

Keep only nodes that are ancestors of the output. Retain only oracle variables
with a source among those nodes, and reindex them. Call their number
`R_used`, and call the remaining circuit size `s_used <= s`.

Every retained family of admissible oracle functions extends to the discarded
variables, for example by assigning each discarded variable the upward closure
of its positive promise side. Original robustness therefore implies robustness
after pruning. The retained rectangle union is a subset of `Gamma`, so its
locality cannot increase. The complete input-output function of the DAG is
preserved under the corresponding projection of oracle assignments.

Here “used” means that the source is syntactically reachable from the output;
finding a semantically minimal representation is unnecessary. In particular,
declared oracle variables whose sources never reach the output cannot be used
to inflate a meaningful profile count. From now on `D`, `R`, and the rectangles
refer to this pruned representation, unless the original size/locality is
explicitly mentioned. Consequently `R <= s_used <= s`.

## 2. The realized positive profiles and their ordinary guards

For each positive hard input define

\[
J(u)=\{j\in[R]:u\in U_j\}.
\]

Let `mathcal J` be the collection of realized profiles, let
`M=|mathcal J|`, and set

\[
P_J=\{u\in U:J(u)=J\},\qquad
D_J(x)=D(x,\mathbf 1_J),\qquad
E_J=\{v\in V:D_J(v)=1\}.
\]

Only nonempty cells `P_J` are included. They partition `U`, so `1 <= M <= |U|`.
Each `D_J` is an ordinary monotone circuit obtained by replacing oracle sources
by Boolean constants. It has at most `s_used` nodes; no search for a small
separator is involved.

### Lemma 1: each guard accepts its own positive cell

For each original oracle define the total monotone function

\[
f_j^{\mathrm{lo}}(x)
 =1\quad\Longleftrightarrow\quad
 \exists a\in U_j\text{ with }a\le x.
\]

Monotone separability makes this a valid interpretation of the original
promise: it is one on `U_j` and zero on `V_j`. At a positive hard input `u`,
the antichain assumption on `U` gives

\[
f_j^{\mathrm{lo}}(u)=1\quad\Longleftrightarrow\quad u\in U_j.
\]

Indeed, `a,u in U` and `a<=u` force equality. Robust correctness for the
simultaneous lower interpretations therefore gives

\[
D_J(u)=D(u,f^{\mathrm{lo}}(u))=1
\qquad (u\in P_J).
\tag{1}
\]

### Lemma 2: each guard's negative acceptance is covered by its profile

For each original oracle define

\[
f_j^{\mathrm{hi}}(x)
 =1\quad\Longleftrightarrow\quad
 \nexists b\in V_j\text{ with }x\le b.
\]

This is total and monotone, equals zero on `V_j`, and equals one on `U_j`
by monotone separability. At `v in V`, the antichain assumption on `V` gives

\[
f_j^{\mathrm{hi}}(v)=1\quad\Longleftrightarrow\quad v\notin V_j.
\]

Fix a realized profile `J`. If `v` belongs to none of the sets `V_j` for
`j in J`, then `1_J <= f^hi(v)` coordinatewise. Monotonicity of `D` in its
oracle inputs, followed by robustness, gives

\[
D_J(v)\le D(v,f^{\mathrm{hi}}(v))=0.
\]

Taking the contrapositive proves

\[
\boxed{E_J\subseteq\bigcup_{j\in J}V_j.}
\tag{2}
\]

The lower and upper interpretations used in the two lemmas need not coincide.
Each is a valid total monotone interpretation, and robustness quantifies over
both independently. Separate antichains suffice for these two arguments.

### Cell-by-cell rectangle containment

For `u in P_J` and `v in E_J`, equation (2) supplies some `j in J` with
`v in V_j`. By the definition of `P_J`, the same index satisfies `u in U_j`.
Consequently

\[
P_J\times E_J
\ \subseteq\
\bigcup_{j\in J}U_j\times V_j
\ \subseteq\ \Gamma.
\tag{3}
\]

This is inclusion of actual hard pairs. It holds before selecting a measure
and therefore yields locality domination for every measure on `U x V`.

For a product measure there is a more explicit row identity:

\[
\mu_{\mathrm{used}}
 =\sum_{J\in\mathcal J}p(P_J)\,
   q\!\left(\bigcup_{j\in J}V_j\right).
\tag{4}
\]

For a fixed `u in P_J`, precisely the rectangle indices in `J` contribute to
its row of the original union. Equation (2) bounds the new row within that
row, including when different original rectangles overlap heavily.

### The empty profile

If some positive input belongs to no positive oracle side, include the cell
`P_empty` and the guard `D_empty(x)=D(x,0,...,0)`. Equation (1) still applies,
and equation (2) gives `E_empty=empty`. Its new rectangle has zero measure.

An ordinary base term `D_empty` could replace its oracle-guarded term without
losing robustness, because it already rejects every negative. The uniform
construction below retains its independent oracle, so the same count covers
all cells without a special case. When `R=0`, this is the sole profile.

## 3. The normal form

Introduce one new oracle input `z_J` for every realized profile, with promises

\[
z_J(P_J)=1,\qquad z_J(E_J)=0.
\]

These promises admit total monotone interpretations, for example the upward
closure of `P_J`: no member of `P_J` lies below a member of `E_J subseteq V`.
The new oracle functions are independent. There is no requirement that `z_J`
be a conjunction, disjunction, or other fixed expression in the old oracles.

Define the new circuit

\[
\boxed{
N(x,z)=\bigvee_{J\in\mathcal J}
       \bigl(D_J(x)\wedge z_J(x)\bigr).
}
\tag{5}
\]

### Robustness

Take an arbitrary independent admissible family of new monotone oracle
functions. For `u in P_J`, equation (1) gives `D_J(u)=1`, and the new promise
gives `z_J(u)=1`. The `J` term accepts `u`.

For a negative `v`, examine each term separately. If `v notin E_J`, then
`D_J(v)=0` by the definition of `E_J`. If `v in E_J`, then the promise forces
`z_J(v)=0`. Every term rejects `v`. Thus the whole circuit is robust on
`U union V`.

### Positive overlap and exact locality

The positive sides are the disjoint nonempty cells `P_J`. Every positive lies
in exactly one, so the new CLO satisfies `A_1`.

Because rectangles with disjoint positive sides are disjoint as sets of pairs,
the exact new product locality is

\[
\boxed{
\mu_{\mathrm{new}}
 =\sum_{J\in\mathcal J}p(P_J)q(E_J)
 \le\mu_{\mathrm{used}}
 \le\mu_{\mathrm{original}}.
}
\tag{6}
\]

The inequalities follow pointwise from (3), or row by row from (2) and (4).
They are union-locality statements, not sums of the original rectangle areas.

### Binary DAG size, sources, and sharing

Copy each fixed ordinary DAG `D_J` once. Preserve the sharing of every internal
gate within that copy. This costs at most `M*s_used` nodes. Add one new oracle
source and one binary AND per cell, then `M-1` binary OR gates to combine terms.
The total is at most

\[
\boxed{
\operatorname{size}(N)
 \le Ms_{\mathrm{used}}+M+M+(M-1)
 =M(s_{\mathrm{used}}+3)-1
 \le M(s+3)-1.
}
\tag{7}
\]

Equal ordinary input sources and equal constant sources across copies can be
merged. The implementation does so, leaving at most `width+2` ordinary and
constant sources and exactly `M` new oracle sources. This merging can only
reduce the bound and ensures the usual convention of at most one source per
label. No gate is replaced by all paths through it, and no tree-size bound is
substituted for the supplied DAG size.

This construction is an instance of the partition-and-guard method documented
in [GUARD_CLO_CONSTRUCTION.md](GUARD_CLO_CONSTRUCTION.md). Its additional content
is the canonical choice of guards from a supplied robust CLO and the
cell-by-cell containment in that CLO's original rectangle union. It is also
consistent with the fixed-oracle expansions used in Section 4 of the
[Krajicek--Oliveira paper](https://arxiv.org/html/1704.06241v3#S4).

## 4. Consequences for the published CLIQUE source

Use the source hard sides: pure `k`-cliques `U_{n,k}`, and complete multipartite
graphs with exactly `k-1` nonempty parts `V_on`. Use uniform positives and the
negative distribution induced by uniformly sampled onto colorings. These sides
are antichains and are monotonically separable. The source's
[Theorem 2(1)](https://arxiv.org/html/1704.06241v3#S1.Thmtheorem2) states that,
for `5 <= k <= n^(1/4)`, a robust CLO with locality at most `1/16` and positive
overlap `A_d` has size `n^{Omega(sqrt(k)/d)}`. Its size convention includes all
source nodes, as specified in Section 2.

Suppose a supplied robust source CLO has size `s` and locality at most `1/16`,
with no assumption on its positive overlap. The normalization has the same
locality upper bound and satisfies `A_1`. The theorem and (7) yield

\[
\boxed{M(s+3)\ge n^{\Omega(\sqrt{k})}.}
\tag{8}
\]

More explicitly, for an absolute lower-bound constant `c>0` in the source
theorem's asymptotic range,

\[
\log_2 M
 \ge c\sqrt{k}\log_2 n-\log_2(s+3).
\tag{9}
\]

Because profiles are subsets of the `R_used` retained indices,

\[
M\le 2^{R_{\mathrm{used}}},\qquad
R_{\mathrm{used}}
 \ge c\sqrt{k}\log_2 n-\log_2(s+3).
\tag{10}
\]

If `s <= n^C` for a fixed `C` and `k(n)` tends to infinity within the stated
range, the negative term in (9) is eventually absorbed by the first term.
Therefore

\[
M\ge n^{\Omega(\sqrt{k})}=n^{\omega(1)},
\qquad
R_{\mathrm{used}}\ge\Omega(\sqrt{k}\log n).
\tag{11}
\]

The growing-`k` qualification is necessary for the stated superpolynomial
conclusion. With constant `k`, equations (8)--(10) remain the applicable bounds;
subtracting an arbitrary polynomial circuit exponent need not leave a positive
lower bound on `log M`.

The interpretation is conditional and structural: **if** a polynomial-size,
small-locality robust source CLO exists, its positive inputs must realize
superpolynomially many oracle-membership profiles. This does not rule out a
polynomial number of oracle inputs, since a polynomial number of bits can have
superpolynomially many realized patterns.

### Relation to bounded positive overlap

If every positive belongs to at most `d` retained positive sides, then

\[
M\le\sum_{i=0}^{\min(d,R)}\binom Ri.
\tag{12}
\]

Only realized subsets count, so this may considerably overestimate `M`. For
`1 <= d <= R`, a useful further bound is

\[
M\le(eR/d)^d.
\]

For example, apply `(1+t)^R` with `t=d/R<=1`: every term with index at most `d`
is at least its coefficient times `t^d`, and `(1+t)^R<=e^d`.

A simpler all-parameter bound is `M <= (R+1)^d` when `d>=1`, by encoding each
subset of size at most `d` as its sorted index list padded with zeros. Combining
`R<=s` with (8) gives

\[
(s+3)^{d+1}\ge n^{\Omega(\sqrt{k})}.
\tag{13}
\]

Thus the normalization recovers the same exponent scale as a bounded-overlap
lower bound, since `d+1` and `d` differ by at most a factor of two for `d>=1`.
If `d=0`, there is just the empty profile and (8) applies directly. The sharper
binomial profile count can also be used without replacing it by a power of `s`.

## 5. Extension back to nonconstant-coloring negatives

The negative domain `V_nc` of all nonconstant colorings with `k-1` available
colors is generally not an antichain. Applying the literal-profile argument
directly on that domain would misuse Lemma 2. The following route is valid for
`3<=k<n`.

Start with a robust CLO on `U union V_nc`. Restrict each negative oracle promise
to `V_j intersect V_on`. The extension lemma in
[SOURCE_DISTRIBUTION_TRANSFER.md, Section 4](SOURCE_DISTRIBUTION_TRANSFER.md#4-robustness-survives-the-restriction)
proves that this restriction preserves robustness: any interpretation allowed
on `U union V_on` extends to the old domain by assigning zero at the omitted
negative points, then extends monotonically to the full cube.

Normalize the restricted CLO by the construction above, using negative
promises `E_J subseteq V_on`. Every graph `v in V_nc` lies below some graph
`w in V_on`. To see this, split its color classes until there are exactly
`k-1` nonempty classes. There are enough vertices because `n>=k-1`; splitting
adds cross-class edges and removes none.

For any independent admissible family of **new** total monotone oracles, the
normalized composition `N(x,z(x))` is itself monotone. It robustly rejects all
of `V_on`. Consequently

\[
v\le w\in V_{\mathrm{on}}
\quad\Longrightarrow\quad
N(v,z(v))\le N(w,z(w))=0.
\]

It therefore robustly rejects all of `V_nc`, while continuing to accept `U`.
The new promises remain exactly `P_J x E_J`; no added negative promise points
are needed. Equation (3) applied to the restricted rectangles shows that their
union is still contained in the original full-domain rectangle union.

Let `r=Pr[onto | nonconstant]`. If `mu_new,on` is the new conditional source
locality, then the full-domain locality is exactly

\[
\mu_{\mathrm{new,nc}}
 =r\,\mu_{\mathrm{new,on}}
 \le r\,\mu_{\mathrm{old,on}}
 \le\mu_{\mathrm{old,nc}}.
\tag{14}
\]

The positive profiles and the size bound are unchanged. To invoke the source
lower bound, one still needs conditional source locality at most `1/16`.
The cited distribution-transfer note supplies the sufficient condition
`mu_old,nc <= 1/50` throughout the source theorem's parameter range. A bare
full-domain `1/16` bound does not automatically survive conditioning at the
same numerical threshold.

## 6. Exact finite algorithm and its limits

The implementation accepts a supplied circuit, explicitly listed oracle
rectangles, and dictionaries of positive and negative rational weights. The
dictionary keys specify the entire hard sides, including zero-weight points.
It performs these steps:

1. Check the separate-antichain assumption, representation validity, and exact
   robust correctness using extremal interpretations.
2. Prune nodes outside the output ancestry and reindex retained oracle inputs.
3. Group every listed positive by its retained membership vector.
4. Replace the old oracle sources by each realized vector's constants, and
   evaluate that fixed DAG on every listed negative to obtain `E_J` exactly.
5. Build the actual DAG in (5), merging equal ordinary and constant sources.
   Return the cells, fixed guards, rectangles, retained-index map, exact masses,
   and source-inclusive size bounds.

After the domain and robustness checks, forming profiles takes
`O(R*|U|)` explicit membership operations. Evaluating all fixed guards costs
`O(M*s_used*|V|)` DAG work, and constructing the result takes at most
`O(M*s_used)` node work. The conservative implementation also computes original
and retained union masses directly over listed pairs. All of these are finite
explicit-input procedures.

For a succinct CLIQUE input description, `|U|=binom(n,k)`, the negative domain
can be very large, and `M` can be as large as `min(|U|,2^R)`. The algorithm does
not promise to enumerate these domains or their realized profiles in polynomial
time in `n` or in the original circuit description. Equation (11) shows that
the profile cost must actually be superpolynomial in the stated hypothetical
polynomial-size source-CLO regime.

This distinction leaves the unrestricted-circuit representation obligation
unchanged. Neither a small reversed-pair set nor an arbitrary Boolean circuit
supplies the robust CLO assumed by this theorem.

## 7. Verification and assumption regressions

Run

```bash
python tools/verify_positive_profile_normal_form.py
```

The standard-library verifier checks:

| Check | Count |
| --- | ---: |
| Exhaustive tiny supplied-CLO candidates | 10,912 |
| Robust candidates normalized to actual DAGs | 2,117 |
| Independent admissible total-oracle function choices for new DAGs | 10,446 |
| Full-cube input/oracle evaluations comparing original and pruned shared DAGs | 4,096 |
| Source graph, rational-weight, zero-mass, and empty-profile cases | 15 |
| Nonconstant-domain extension cases | 3 |
| Checks that a full-domain negative has an onto refinement | 201 |
| Individual new hard pairs checked against original rectangles | 3,721 |
| Invalid or unsupported inputs rejected | 10 |

The checks compare actual guards and DAG outputs, preserve shared subcircuits,
test source interning and every oracle index, verify each profile cell and its
negative acceptance set, compare exact rectangle-union masses, and test
pointwise containment independently of weights. In one shared-DAG example,
discarding unused promises lowers locality from `1` to `9/25`; normalization
then lowers it to `1/4`. The new profile count there is four.

Two small robust examples show why the main constructor rejects comparable
hard sides. With `D=y`, `U={01,11}`, `V={00}`, and promise `{01} x {00}`, the
positive `11` has an empty literal profile but inherits a forced oracle one;
the guard `D_empty` does not accept it. With `U={11}`, `V={00,01}`, and promise
`{11} x {01}`, the fixed-one guard accepts `00`, although `00` is outside the
literal negative promise side. Negative zeros are inherited downward. These
are precisely the two places where the antichain hypotheses enter the proof.

The graph tests include small parameter values outside the source lower
bound's asymptotic range. They test the finite construction, its accounting,
and the domain extension. The asymptotic conclusions follow from the proofs
and the cited source theorem, not from these enumerations.
