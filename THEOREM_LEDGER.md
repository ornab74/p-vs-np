# Theorem Ledger

This file records the actual dependency graph of the program. A claim may move to `proved` only after a complete statement, parameter regime, quantifier order, and proof are present.

| ID | Claim | Current status | Main obstruction |
|---|---|---|---|
| T0 | Formal layered language is in NP | proved | Fixed-width witness verification is polynomial-time. |
| T1 | Formal layered language is NP-complete | proved | Standard 3SAT-to-layered-compatibility reduction. |
| T2 | Explicit affine-hashed layered language has deterministic many-one NP-hardness for nonzero hash length | proved for the variable-parameter language | `POSITIVE_HASH_HARDNESS.md`: fixed width one, even with a full-row-rank sentinel hash. The reduction chooses its seed and makes hashing redundant on valid witnesses. |
| T2a | Positive-width hardness implies hardness under a unique-witness or typical-random-seed promise | not established | Chosen-seed hardness does not supply isolation or average-case hardness. |
| T3 | Original graph-only FORCE supports witness extraction | false | A surviving witness can avoid the proposed prefix. |
| T3a | Formal layered language has exact same-length vertex and assignment pinning | proved after mask-intersection correction | Pinning intersects existing masks with a singleton, including contradictory empty masks; it must never reopen forbidden choices. |
| T3b | Worst-case decision correctness gives polynomial same-length witness extraction | proved for corrected redesigned language | At most `B+t*d` calls on promised YES inputs; one additional initial decision query handles arbitrary inputs. Finite verifier covers pre-restricted masks and fixed affine hashes. |
| T4 | Free field variables close clique-prefix extraction | false as stated | They solve a residue only after the clique is fixed. |
| T5 | Verified-witness polynomial FOCUS exists | proved | Singleton positional masks and isolated outside vertices. |
| T5a | BRC is an exact semantic identity | proved on displayed-witness slices | Does not imply global influence or syntax. |
| T5b | SRC has polynomial seed length and exact unused-seed resampling | proved for per-vertex affine hash | Pairwise independence retained. |
| T5c | Complete length-preserving SPA identity exists | proved on focused trivial-hash instances | Identifies semantic AND only. |
| T6 | Small off-witness resampling influence implies closeness to a witness-block function | proved under named product measure | Conditional Efron--Stein; function theorem only. |
| T6a | Single-resample audit rejection equals average resampling influence | proved | Repetition follows `E[1-(1-p(X))^k]`, not `delta/k`. |
| T6b | Repeated audits with failure `delta` imply influence `O(delta/k)` | false without uniformity | Rare catastrophic contexts survive amplification. |
| T6c | SPA plus stability forces LocalNOT syntax | false / unsupported | Equivalent circuits can contain canceled mixed NOT gates. |
| T6d | Any black-box audit can upper-bound NOT count of a circuit representation | false | Functionally equivalent circuits are indistinguishable; arbitrary canceled negation gadgets may be inserted. |
| T6e | Audit-measure closeness transfers automatically to hard CLIQUE pairs | false | Requires domination, coupling, cleanup, or pointwise theorem. |
| T7 | Focused trivial-hash language has exact monotone DNF over SAT-oracle bits and graph edges | proved | Size can be exponential in `t`. |
| T7a | Every small unrestricted circuit for a monotone function has polynomial monotone simulation | false in general | Known exponential monotone/nonmonotone gaps. |
| T7b | Layered audits imply special polynomial-size monotone/CLO compression | open and central | Must exploit structure beyond monotonicity. |
| T7c | Generic dual-rail conversion gives usable CLO locality | false | The construction has locality exactly `1`, above known lower-bound regimes. |
| T7d | Auxiliary-only audits constrain graph-edge subcircuit | false | Any graph-only circuit passes them. |
| T7e | A general circuit has a well-defined KW orientation-defect mass on named hard-pair distributions | proved as a representation-level invariant | Reversed terminal literals define the defect set; equivalent circuits can have different defect. |
| T7f | Small KW orientation defect yields a polynomial-size CLO of comparable locality | open | Requires an explicit circuit-to-CLO construction and rectangle accounting. |
| T7g | Every Boolean gate function has a unique minimal orientation equal to its set of decreasing hypercube coordinates | proved | `CERTIFIED_ORIENTATION_MODEL.md`; finite verification is exponential in gate fan-in but exact. |
| T7h | Layered CLIQUE inherits `d(4w+1)=Omega(m)` for circuits whose every gate has orientation weight at most `w` | proved from Koroth--Sarma and exact projection | Restricted depth theorem only. |
| T7i | Layered CLIQUE inherits the mixed sparse/dense-negation lower bound | proved from corrected Koroth--Sarma theorem and exact projection | Allows a few arbitrary dense negations plus additional negations with small orientation support. |
| T7j | Layered CLIQUE inherits the vertex-support orientation depth lower bound | proved from Koroth--Sarma and exact projection | Measures graph vertices incident to oriented edge variables. |
| T7k | Minimal orientation weight and incident-vertex support are mechanically computable for finite gate truth tables | proved | Exact but exponential in gate arity. |
| T7l | Small random decreasing-edge audit rejection implies small orientation support | false without a violation-mass margin | The spike function has full support `N` but rejection probability `2^{-(N-1)}`. |
| T7m | Under the promise `nu_i=0` or `nu_i>=tau`, edge-audit error `delta` bounds orientation support by `N delta/tau` | proved | Useful only if a nontrivial `tau` follows from special structure. |
| T7n | Two-sided certificate complexity gives an anti-hiding margin `nu_i>0 => nu_i>=2^{-(C0+C1-2)}` | proved | Decreasing endpoints' certificates generate a violating subcube. |
| T7o | Gate-wise bounds `C0+C1<=c` and directional audit mass `delta` imply orientation weight at most `N delta 2^{c-2}` | proved | Activates the sparse-orientation depth theorem for this certified restricted class. |
| T7p | Full edge-flip mass plus two-sided certificates bounds ordinary variable support by `N delta_flip 2^{c-2}` | proved | Supplies the support quantity used by the mixed-negation theorem when internal-gate hypotheses are available. |
| T7q | Small average gate violation mass implies few high-orientation exceptional gates | proved by summation and Markov | Still requires white-box access to internal gate masses and certificate bounds. |
| T7r | Two-sided certificates automatically give polynomially many CLO rectangles | false in general | Constant certificate sum gives polynomially many candidate pairs, but logarithmic sum gives only quasipolynomial count. |
| T7s | Small certificate complexity implies small CLO locality | false | A single negated edge literal has `C0+C1=2` but its natural clique--multipartite rectangle has locality bounded away from zero and approaching `1`. |
| T7t | Compatible certificate pairs define valid gate-separation rectangles | proved | Robust CLO correctness and hard-pair coverage remain separate obligations. |
| T7u | Fixed vertex anchors give exact low-locality clique--multipartite rectangles | proved | Exact locality formula in `WITNESS_TEMPLATE_LOCALITY_CALCULUS.md`. |
| T7v | A large family of constant-size witness anchors can satisfy constant `A_d` | false | If `s(d+1)<=k`, condition `A_d` forces at most `d` distinct size-`s` anchors. |
| T7w | The complete family of edge-witness rectangles has low union locality | false | It covers every hard pair, so union locality is exactly `1`, and each positive clique lies in `binom(k,2)` positive sides. |
| T7x | For monochromatic-anchor rectangles, condition `A_d` implies union locality at most `d/(k-1)` | proved | Averaging gives total positive mass at most `d`; every anchor of size at least two has negative mass at most `1/(k-1)`. |
| T7y | Polynomial-size anchor families with constant `A_d` and locality below `1/50` exist | proved | Pairwise disjoint anchors of size `floor(k/(d+1))+1` give `Theta(n/k)` rectangles, `A_d`, and locality at most `d/(k-1)`. |
| T7z | Such bounded-load anchor families automatically cover all exceptional pairs of a small circuit | false from total defect alone | A function-preserving `O(n^2)` wrapper programs a defect slice `{K_B0} x V` of mass `1/binom(n,k)` containing pairs with no monochromatic anchor of size at least three. |
| T7aa | Small representation-level KW defect implies large-anchorability of every reversed pair | false | `KW_DEFECT_PROGRAMMING_BARRIER.md`; deterministic descent can be programmed by an equivalent wrapper. |
| T7ab | The programmed nonanchorable slice has cheap arbitrary-rectangle cleanup | proved | `{K_B0} x V` has locality `1/binom(n,k)` and positive overlap one, showing large anchors need not be the only oracle shape. |
| T7ac | Unrestricted circuits admit a polynomial-size robust hybrid representation with useful cleanup | open and central | An error-set cover alone does not construct a robust circuit. Sparse cleanup collapses by T7af; the explicit rainbow-guard construction has superpolynomial size in the hard regime. No required polynomial representation follows from unrestricted circuits. |
| T7ad | Monochromatic-anchor oracles can be eliminated from any robust CLO | proved | Every anchor contains an edge whose input literal separates its oracle promise; substitute it using robustness. |
| T7ae | Cleanup oracles supported on `r` listed positive cliques share an ordinary monotone implementation | proved | The DNF of those clique certificates uses `O(r*k^2)` gates and rejects every `(k-1)`-colorable negative graph. |
| T7af | A robust anchor-plus-sparse-positive-cleanup CLO has ordinary monotone size at most `s+O(r*k^2)` | proved | `HYBRID_CLO_PROTOCOL_CONTRACT.md`; polynomial cardinality and polynomial rectangle count are different conditions. This transfers restricted lower bounds, not unrestricted ones. |
| T7ag | Local positive/negative set inclusions at DAG nodes suffice for robust CLO correctness | proved | Topological induction in `HYBRID_CLO_PROTOCOL_CONTRACT.md` preserves shared nodes; producing the certificate from an unrestricted circuit remains open. |
| T7ah | Reached-path KW defect equals natural feasible-leaf error | false | A redundant off-path negative literal has path defect zero and feasible-leaf error `2/7` in the conditioned `n=4,k=3` example. |
| T7ai | Two extremal monotone oracle families exactly characterize robust CLO correctness | proved | `ROBUST_CLO_CHARACTERIZATION.md`: test lower oracles on positives and upper oracles on negatives. Failure supplies an admissible total-monotone countermodel; finite explicit hard sets may be exponentially large. Source antichain specialization is credited to Krajicek--Oliveira, Claims 1--2. |
| T7aj | Closure-based local DAG certificates are necessary and sufficient for robust correctness | proved | Canonical gate labels come from the extremal evaluations. On source CLIQUE antichains the closures equal the original promise sides, making T7ag complete there. Closures do not replace locality rectangles. |
| T7ak | Positive partitions and monotone guards give robust CLOs with `A_1` and exact weighted locality | proved | `GUARD_CLO_CONSTRUCTION.md`: use `D=OR_j(g_j AND y_j)` and negative promise `V_j={v:g_j(v)=1}`; locality is the positive-part-weighted negative acceptance probability. |
| T7al | Tiny locality and one rectangle imply a cheap monotone oracle implementation | false | `RAINBOW_RECTANGLE_HARDNESS.md`: a rainbow rectangle with locality at most `(k/n)^s` inherits residual `CLIQUE_{n-s,k-s}` monotone hardness by a graph-join projection. Applies to total monotone implementations, not outer-CLO size. |
| T7am | Explicit CLIQUE guard CLOs attain `n^{O_epsilon(sqrt(k))}` size, locality at most `epsilon`, and `A_1` | published result reproduced and verified | Krajicek--Oliveira, Section 4, Lemma 2. Exact coloring formulas, canonical partition counts, and executable constructions are in `GUARD_CLO_CONSTRUCTION.md`; no polynomial-size unrestricted compiler is supplied. |
| T7an | Arbitrary mixed clique-guard covers retain an `n^{Omega(sqrt(k))}` active-term cost at locality at most `1/16` | proved for the stated architecture and source parameter regime | `CLIQUE_GUARD_COVER_TRADEOFF.md`: exact weighted locality plus collision and containment estimates. Counts active terms/distinct oracle inputs in this partition construction; not arbitrary equivalent circuits. |
| T7ao | A union of `R` rectangles of product mass `mu` has weighted vertex-cover cost `tau` with `tau^2<=R*mu` | proved for finite nonnegative measures | `RECTANGLE_VERTEX_COVER.md`: exact flow/cut duality and a rectangle-wise marginal packing argument. No overlap assumption or normalization is needed; a supplied cover count is not claimed to be minimum. |
| T7ap | A robust CLO on separately antichain hard sides admits same-size ordinary monotone approximation with total conditional error at most `min(1,sqrt(R*mu))` | proved | `ORACLE_FIXING_SIMULATION.md`: orient a minimum cover and apply the extremal sandwich. The cut optimizes a rectangle-only certificate, which can exceed actual circuit error. Full-support zero locality gives exact fixing even on general domains. |
| T7aq | The square-root error bound can be attained by every constant assignment of a supplied DAG | proved | Selector-and-marker examples have `mu=epsilon^2/R` and total error `epsilon`. Another one-input monotone circuit is exact, so this is fixed-DAG sharpness, not representation-independent hardness. |
| T7ar | A robust CLO has exact ordinary monotone simulation of size at most `s+N+tau_cost` | proved with explicit potentially exponential repair cost | `ORACLE_FIXING_EXACT_CLEANUP.md`: weight forced-promise vertices by positive Hamming weight and negative missing-bit count, fix constants using a minimum cut, then add positive terms and negative clauses. The cost is optimal for this certificate, not for arbitrary equivalent circuits. |
| T7as | Original promise locality always controls constant-fixing error on arbitrary hard domains | false | `ORACLE_CLOSURE_LOCALITY.md`: one singleton promise has locality `4^{-(N-1)}` but forces a whole coordinate function; both constants have total error one. Forced-closure locality is one. |
| T7at | A size-`s` distributional monotone lower bound with total error at least `epsilon` implies `R*mu>=epsilon^2` for robust CLOs of size at most `s` | proved conditionally on that lower-bound hypothesis and antichain domains | Exact separation alone does not give the distributional premise. The corresponding unconditional simulation theorem is T7ap. |
| T7au | Independently safe literal repairs on the source CLIQUE domain have rigid full-clique terms and full-nonedge clauses, each serving only one target | proved for the exactly-`(k-1)`-partite negative domain | `CLIQUE_REPAIR_CERTIFICATE_RIGIDITY.md`: omitted literals have explicit opposite-side witnesses. Gives exact budgets for fresh unshared trees, not shared DAGs or jointly unsafe stages. A non-onto negative counterexample limits the clause statement. |
| T7av | Exponentially large optimal literal-repair cut, even with individually rigid certificates, forces a large shared monotone repair | false | `SHARED_THRESHOLD_REPAIR.md`: on adjacent Hamming layers a robust one-oracle CLO has `mu<=2^(-2t-1)` and `tau_cost>=t*3^t`, but a shared exact repair has `O(t^3)` nodes. This threshold example does not assert cheap CLIQUE repair. |
| T7aw | A rare negative family can require a superpolynomial standalone monotone filter accepting all positive cliques, even with arbitrary DAG sharing | proved by residual CLIQUE projection in the source parameter regime | `MONOCHROMATIC_NEGATIVE_CLEANUP_HARDNESS.md`: duplicate one vertex into an independent anchor; locality is at most `(k-1)^(1-s)`, and the residual instance has `n-s+1` vertices. The positive-repair counterpart follows from the earlier rainbow projection. No cheap base approximation is assumed. |
| T7ax | Exact actual-error threshold optimization over constant assignments of a supplied robust CLO is NP-complete | proved for explicitly listed finite inputs with exact rational weights | `ORACLE_FIXING_OPTIMIZATION_COMPLEXITY.md`: Vertex Cover reduction already uses uniform measures, one-hot hard inputs and `A_1`. A compact weighted version has exponentially small locality. Does not concern the source CLIQUE distribution, arbitrary equivalent circuits, or constant-additive approximation. |
| T8 | An unrestricted-derived polynomial-size representation has sufficiently small CLO locality | open | Explicit robust guard families solve locality and overlap at superpolynomial size. The required unrestricted-to-polynomial-size representation remains missing. |
| T8a | Known arbitrary-depth CLO CLIQUE lower bound applies to the proposed unrestricted conversion | not established | Distribution transfer is now proved in T8d; a valid robust CLO construction with the required size, locality and overlap bounds is still missing. |
| T8b | Small distributional error gives polynomial-size exact cleanup on the hard sets | not established for cleanup derived from a supplied small base without additional structure | T7ar gives a sufficient literal-cost budget; T7av shows that large literal cost alone does not rule out a small shared repair. Neither budget follows from error mass. T7aw does not assume a cheap base circuit with precisely those errors. |
| T8c | Average-case cleanup is generically cheap | false for arbitrary standalone universally safe repairs | T7aw and the rainbow projection give tiny exception families whose universally safe monotone repairs inherit CLIQUE hardness, allowing sharing. This statement does not settle the supplied-small-base version in T8b. |
| T8d | Repository nonconstant-coloring locality transfers to the published surjective-coloring lower-bound measure | proved in the published parameter regime | `SOURCE_DISTRIBUTION_TRANSFER.md` controls conditioning and extends arbitrary admissible oracle interpretations; locality `1/50` transfers below the source's `1/16` threshold. |
| T8e | Constant-fixing approximation transfers to the nonconstant-coloring domain with error at most `min(1,delta+sqrt(R*mu_nc))` | proved for a supplied robust CLO | `ORACLE_CLOSURE_LOCALITY.md`: preserve robustness under restriction, retain original negative weights of mass `r=1-delta`, and add omitted-domain error. A separate closure bound uses `muhat_nc<=mu_retained+kappa*delta`, with no overlap factor. |
| T9 | Hard graph projection matches a lower-bound parameter regime | clarified | Fixing CLIQUE parameter bits preserves polynomial circuit size under `NP subseteq P/poly`. |
| T9a | Formal layered language has superpolynomial lower bound for circuits with at most `(1/6) log log m` NOT gates | proved from Amano--Maruoka | Exact polynomial projection to their CLIQUE family. |
| T9b | Audits imply an equivalent small circuit with few NOT gates | open | Canceled-wrapper indistinguishability rules out bounds on the supplied circuit's syntax, not function-invariant equivalent-representation theorems. A normalization proof is still missing. |
| T9c | Sparse or mixed orientation alone separates unrestricted `P/poly` | false / insufficient | The unrestricted assumption supplies circuits with no known orientation-support or certificate bound. |
| T10 | Therefore `NP not subseteq P/poly` | not established | Must construct a lower-bound-compatible representation from unrestricted circuits, or prove another unrestricted lower bound. Passing finite checks does not discharge this obligation. |

## Required proof format

For every theorem or lemma, include exact parameters and quantifiers; circuit and input model; reduction type; error notion and distribution; size/advice accounting; smallest counterexamples; and explicit dependencies.

## Immediate priority order

1. Construct a polynomial-size representation and its robust DAG certificate
   from an unrestricted circuit; a cover of `Rev_C` is not sufficient.
2. Use T7ai--T7aj to check robustness of a proposed representation and expose a
   concrete countermodel on failure. Explicit finite labels are not automatically
   polynomial-size certificates or efficiently constructible objects.
3. Account simultaneously for oracle count, locality and positive-side overlap.
   Anchor plus sparse cleanup collapses by T7af; rainbow guards can carry hard
   promises, but T7an prevents merely changing their cover from removing the
   displayed architecture's square-root exponent.
   The fixing theorem is informative only with small `R*mu`; exact cleanup
   requires an explicit small repair, possibly a controlled `tau_cost` or a
   smaller shared DAG. T7av prevents interpreting a large literal cut as a
   general circuit lower bound. T7aw proves hardness for specific standalone
   safe promises, without assuming a cheap base circuit. Neither construction
   follows from an unrestricted circuit merely because a small error set has
   been identified. T7ax also separates the tractable rectangle certificate
   from exact actual-error optimization for a supplied circuit.
4. If using a protocol-to-CLO theorem, bound consistency-set communication and
   every feasible bad leaf, not only the single reached terminal.
5. Apply the published parameter regime through T8d and account for the factor
   `d` in the lower-bound exponent. Preserve the distinction between finite
   verification, restricted results and an unrestricted separation.
