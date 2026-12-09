# Average oracle certificate load

## Result and scope

The positive-profile mass theorem also constrains the number of forced oracle
ones needed to certify an individual positive input. This note turns that
constraint into a lower bound on their **average**, after unused oracle inputs
have been removed. It applies to a supplied robust monotone circuit with local
oracles (CLO), under the source distribution and the explicit size regime below.
It does not construct such a representation from an unrestricted circuit.

Let the supplied circuit have size `s`, counting all DAG nodes, and let `R` be
its number of syntactically used oracle variables. For a positive input `u`, put

\[
 J(u)=\{j:u\in U_j\},\qquad
 w_*(u)=\min\{|K|:K\subseteq J(u),\ D(u,1_K)=1\}.
\]

Here `1_K` is the Boolean vector which is one exactly on `K`; it is a constant
assignment in this definition. The hard sides are separately antichains, so
robustness guarantees `D(u,1_J(u))=1`. The minimum therefore exists. An empty
support is permitted. Fix a deterministic minimum-cardinality choice `K_*(u)`,
breaking ties by the increasing list of indices, and write

\[
 \bar w_*={\mathbb E}_{u\sim p}|K_*(u)|.
\]

The expectation of the minimum is independent of this tie-breaking rule. The
entropy of the chosen support need not be, but the lower bound used here holds
for every deterministic accepting-support selector.

Suppose the finite source approximation parameters give `0<A<1` and
`c=eta-B>0`, as in
[POSITIVE_PROFILE_MASS_BOUND.md](POSITIVE_PROFILE_MASS_BOUND.md). If the
rectangle-union locality is `mu`, set

\[
 h_0=\max\{0,1-\mu/c\}\log_2(1/A).
\]

Then

\[
 \boxed{\quad
 h_0\le H(K_*)\le
 \sum_{j=1}^{R}h_2\bigl(\Pr[j\in K_*]\bigr)
 \le R h_2(\bar w_*/R).
 \quad}                                                     \tag{1}
\]

For `R>=1` there is also the convenient explicit consequence

\[
 \boxed{\quad
 \bar w_*\ge
 \max\left\{0,\frac{h_0}{\log_2(R+1)}-1\right\}.
 \quad}                                                     \tag{2}
\]

The right side can be strengthened by substituting the effective locality
`nu=sum_K p_K beta_K<=mu` of the chosen support cells for `mu`. All logarithms
in the entropy formulas are base two; `h_2` denotes binary entropy, with
`0 log 0=0`.

## 1. Why the support entropy has a lower bound

Partition positives by the value of `K_*(u)`. Let `p_K` be a cell's probability,
let `D_K(x)=D(x,1_K)`, and let `beta_K` be its negative acceptance probability.
Each guard `D_K` accepts every positive assigned to it. Robustness implies

\[
 \{v:D_K(v)=1\}\subseteq\bigcup_{j\in K}V_j.
\]

Indeed, outside that union, the greatest admissible oracle vector at a negative
input is coordinatewise at least `1_K`. Acceptance by `D_K` would contradict
robust negative rejection. Because every assigned positive belongs to `U_j`
for every `j in K`, each new rectangle is contained in the original rectangle
union. Consequently `nu=sum_K p_K beta_K<=mu`.

The finite directional approximation theorem gives the dichotomy

\[
 \Pr_U[D_K=0]\ge 1-A
 \quad\hbox{or}\quad
 \beta_K\ge c.
\]

If `p_K>A`, the first alternative is impossible, since the guard accepts its
entire cell. The total probability in these strictly heavy cells is therefore
at most `nu/c`. The remaining cells carry probability at least
`delta=max(0,1-nu/c)`, and each has probability at most `A`. Their entropy
contribution is at least `delta log_2(1/A)`. This proves the lower bound in
(1), including for the minimum-cardinality selector. Full details of the
finite source parameters and their separate-antichain hypotheses are in the
linked mass theorem and
[SOURCE_DISTRIBUTIONAL_MONOTONE_BOUND.md](SOURCE_DISTRIBUTIONAL_MONOTONE_BOUND.md).

This argument does not assume that an arbitrary constant assignment is itself
an admissible oracle interpretation. It uses constant assignments only to
define ordinary guards, and admissible extremal interpretations to prove the
rectangle containment.

## 2. Entropy upper bounds from the average support size

Let `X_j` be the indicator that `j` belongs to `K_*`, and put
`theta_j=E X_j`. A subset is uniquely determined by its indicator vector, so
`H(K_*)=H(X_1,...,X_R)`. Entropy subadditivity gives

\[
 H(K_*)\le\sum_j h_2(\theta_j).
\]

For completeness, this inequality follows by comparing the joint distribution
`P` with the product `Q` of its marginals. Their relative entropy satisfies

\[
 0\le\sum_x P(x)\log_2\frac{P(x)}{Q(x)}
    =\sum_j H(X_j)-H(X_1,\ldots,X_R).
\]

Nonnegativity follows from `ln t<=t-1`, applied to `t=Q(x)/P(x)` on positive
`P` support, and summing. A zero marginal forces the corresponding indicator;
thus no positive-probability joint outcome has zero product-marginal mass.
Binary entropy is concave: on `(0,1)`,
`h_2''(x)=-1/[ln(2) x(1-x)]<0`, with continuous endpoint values. Since
`sum_j theta_j=bar w_*`, Jensen's inequality proves the last part of (1).

For an explicit bound without inverting binary entropy, let `W=|K_*|`. The
entropy chain rule and the number of subsets of a specified cardinality give

\[
 \begin{aligned}
 H(K_*)&=H(W)+H(K_*\mid W)\\
 &\le\log_2(R+1)+{\mathbb E}\log_2\binom{R}{W}\\
 &\le\log_2(R+1)+\bar w_*\log_2 R\\
 &\le(\bar w_*+1)\log_2(R+1).
 \end{aligned}                                               \tag{3}
\]

The entropy of a variable on at most `m` outcomes is at most `log_2 m`, by
the same relative-entropy argument against the uniform distribution.
Also `binom(R,w)<=R^w`, including `w=0`. Formula (2) follows from (3).
For `0<bar w_*<=R`, (1) has the additional valid simplification

\[
 H(K_*)\le\bar w_*\log_2(eR/\bar w_*).
\]

The denominator `bar w_*` inside the logarithm matters when the mean is less
than one. No assumption that a nonempty support is always required has been
made. If `bar w_*=0`, the support is almost surely empty and its entropy is
zero. If `R=0`, the same conclusion holds and the expression `bar w_*/R` in
(1) is replaced by this boundary statement. Thus a positive `h_0` itself
rules out `R=0`.

## 3. Explicit source CLIQUE consequence

Use uniform positive pure `k`-cliques and the source negative measure induced
by uniform onto colorings into `k-1` colors. Suppose

\[
 n\ge 2^{256},\quad 5\le k\le n^{1/4},\quad
 \ell=\lfloor\sqrt{k}\rfloor,\quad
 s\le n^{\ell/16},\quad \mu\le1/16.
\]

The previously proved source estimates give
`A<=a_0=n^(-ell/16-3/4)` and `c>=1/4`. At least `3/4` of the support-label
probability is therefore on cells of mass at most `a_0`, and

\[
 H(K_*)\ge h_{\rm src}
   =\left(\frac{3\ell}{64}+\frac9{16}\right)\log_2 n.
\]

For `R>=1`, this gives the finite formula

\[
 \boxed{\quad
 \bar w_*\ge
 \max\left\{0,
 \frac{(3\ell/64+9/16)\log_2 n}{\log_2(R+1)}-1
 \right\}.
 \quad}                                                     \tag{4}
\]

In a family with `k(n)->infinity`, fixed `a>0`, and `s<=n^a`, the stated size
regime holds eventually. Pruning gives `R<=s<=n^a`. For `n>=2`,
`log_2(R+1)<=a log_2 n+1<=(a+1)log_2 n`. Hence the completely explicit weaker
estimate

\[
 \bar w_*\ge
 \max\left\{0,\frac{3\ell/64+9/16}{a+1}-1\right\}
 =\Omega(\sqrt{k}).                                         \tag{5}
\]

Finally, every selected support is contained in its forced profile. Linearity
of expectation therefore yields

\[
 \boxed{\quad
 \sum_{j=1}^{R}\Pr_U[U_j]
 = {\mathbb E}_U|J(u)|
 \ge\bar w_* =\Omega(\sqrt{k})
 \quad}                                                     \tag{6}
\]

in that polynomial-size growing-`k` regime. This is a necessary **average
positive overlap** condition, not just a claim that one exceptional positive
has a large overlap. Adding redundant promises can inflate the overlap; using
minimum accepting supports prevents that inflation from explaining away (5).
The average minimum load is intrinsic to the supplied pruned representation,
not invariant under replacement by a different circuit.

## 4. What remains open

Large average support load is allowed for a general robust CLO. The result
does not preclude a small representation with that load, does not establish a
lower bound for unrestricted Boolean circuits, and does not supply the missing
unrestricted-to-robust-CLO transformation. The source parameter restrictions
and the specified negative measure are essential to the numerical corollary.
An arbitrary domain cannot be substituted into its entropy premise.

Computing the minimum support here is a definition and a finite reference
procedure. The verifier enumerates subsets; no efficient compiler on succinct
domains is claimed. The argument uses elementary entropy inequalities and the
repository's directional source estimate, with no claim of novelty.

## 5. Executable checks

Run `python tools/verify_oracle_certificate_load.py`. The reference procedure
audits a supplied CLO, prunes dead DAG nodes and unused oracle variables,
chooses a minimum support for every explicitly listed positive, and reports
exact rational means and marginal probabilities. Independent enumeration of
all Boolean constant vectors checks minimum cardinality and tie-breaking.
The checks also compare refined locality, support probabilities, and full
profile overlap; exercise shared DAGs, redundant promises, empty supports,
and `R=0`; and evaluate the entropy inequalities on exact rational subset
distributions. Floating point is used only for finite logarithm comparisons,
with an explicit tolerance. The proof above supplies the inequalities for
all distributions; finite checks do not establish the asymptotic conclusion.

The completed finite run covers:

| Check | Count |
|---|---:|
| Varying-profile shared-DAG instances | 2,304 |
| Independent constant-vector evaluations in those instances | 70,800 |
| Source graph and zero-oracle cases | 8 |
| Further independent constant-vector evaluations | 118 |
| Exact-rational subset distributions for entropy inequalities | 78 |
| Conditional source-parameter arithmetic cases | 27 |
| Invalid inputs rejected | 11 |

The varying-profile family has positive inputs requiring respectively zero,
one, two, and three oracle ones. Their probabilities are `1/10,2/10,3/10,4/10`,
so the exact mean minimum load is two. All admissible forced profiles for
these inputs are exercised, including redundant positive promises and two
unreachable oracle sources. The rare singleton-support regression also shows
why the term `bar w_*` cannot be dropped from inside `log_2(eR/bar w_*)`.
