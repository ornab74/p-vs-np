# Current Research Status

Updated: 2026-12-10. This continuation starts from draft PR #1 at
`18ccca371c4c73e9c147c0c8031879ca0236c422`.

## Latest continuation: one-sided hazard elimination and restriction amplification

[ONE_SIDED_HAZARD_RESTRICTIONS.md](ONE_SIDED_HAZARD_RESTRICTIONS.md) formalizes research idea 299 and gives a quantitative induced-subgraph bound on any supplied unrestricted full-CLIQUE circuit. The classical lower-literal-endpoint extraction converts definite acceptance of every partial clique certificate to exact monotone CLIQUE. Partial definite acceptance can be amplified by vertex permutations. For alpha_r the fraction of pure clique certificates stably accepted after isolating <=r outside vertices, alpha_r<=((s+1)(ln binom(m,k)+2)/L(m,k))*binom(n-k,m-k)/binom(n-k-r,m-k). Using Blasiok--Meierhoefer CCC 2025 Corollary 5, k=ceil(log_2 n), polynomial circuit size, and r<=n/(log_2 n)^(1+epsilon) for fixed epsilon>0, this fraction is n^-Omega_epsilon(log log n).

A refined zero-profile bound distinguishes outside vertices touched by zero edges crossing the clique and remaining outside zero edges. For budgets c=n/k^(1+epsilon) and d=n^2/k^(3+2epsilon) it gives the same negligible fraction. A separate counting barrier shows a deterministic list of ell witnesses can stably include the original clique across all completions of at most ell pure clique certificates without extra zeros; stable witness selection is not stable acceptance. Syntactic tautology padding defeats bounds for arbitrary supplied representations, and the existence of an equivalent efficient sufficiently stable representation remains unproved. No complexity separation follows.

The previous [53-suite CI](https://github.com/ornab74/p-vs-np/actions/runs/48493742513) passed. The new standalone checker passed 14,880 sound-mask graph checks, 110 restriction inequalities, 19,776 exact zero-profile inequalities, 288 selector partial-assignment cases and 44 selector inequalities. The manifest now contains 54 suites; these finite checks do not prove asymptotic statements. No independent mathematical review or literature priority claim is made.

## Previous continuation: exact frozen invariants and helper-circuit lower bounds

[FROZEN_INVARIANT_CLIQUE_PROJECTION.md](FROZEN_INVARIANT_CLIQUE_PROJECTION.md) gives a monotone coordinate projection of every n-vertex k-CLIQUE instance, k>=11, into a connected diameter-two graph H at threshold K=k+1. The position expansion has k independent parts and clique number min(k,omega(G)); join a universal vertex to its disjoint union with r+1 five-cycle-join gadgets. The output has m=n*k+(r+1)*(k+14)+1 vertices, omega(H)=K-1 or K according to the exact original answer, chi(H)=K+4, and theta(complement(H))=K-11+5sqrt(5). Thus the exact invariant level-set promise is NP-hard. Any deletion of at most r vertices leaves one gadget intact, so these exact invariant values stay constant except for subtracting one when the universal vertex is deleted.

A fan-in-two monotone graph DAG, even with arbitrary helper computations depending solely on exact theta and chromatic-number values for fixed bounded-deletion subsets (or adaptive invariant-only queries), becomes an ordinary monotone circuit by fixing the helpers on the projection. Its size satisfies s+2>=n^Omega(sqrt(k)); for r=0 and k=floor(n^(1/4)), this is exp(Omega(m^(1/10)*log(m))). For robust local oracles promised on the projected source hard sets, coordinate pullback preserves locality, both overlaps, and robustness under every admissible interpretation, so the revised source theorem transfers s+2>=n^Omega(sqrt(k)/d) at locality <=1/16 and maximum positive overlap d. These are restricted-model bounds, not an unrestricted lower bound. Graph-dependent deletion-set descriptions or arbitrary negated raw coordinates are not free helper inputs.

The previous [52-suite run](https://github.com/ornab74/p-vs-np/actions/runs/48492408403) completed successfully. The new locally executed checker passed 4,306 exhaustive small position cases, 45 larger structural projection cases, 7 gadget checks, 1,350 bounded-deletion checks, and 180 order-embedding checks. The final checker replaces a timed-out large exhaustive search with direct structural and witness checks. It does not implement a theta solver. The updated runner lists 53 suites. No independent mathematical review or P vs NP proof is claimed.

## Previous continuation: quadratic maximal gap family and randomized audit barrier

[MAXIMAL_GAP_FAMILY_AND_RANDOMIZED_AUDIT.md](MAXIMAL_GAP_FAMILY_AND_RANDOMIZED_AUDIT.md) gives a fixed-label family of 2^((1/8-o(1))*n^2) maximal K_k-free graphs with theta(complement)>=k. Its downward closure has an O(N)-gate monotone guard but variable-only CNF correction requires one clause per member. Fixed single-point patches yield randomized exact-audit query lower bounds for the enlarged promise; the analogous full-CLIQUE polynomial-size result is conditional on a supplied small full-CLIQUE circuit. The same note gives an exact disjoint-union projection into theta>=k and chi>=k. These results were published in commit db7e3f4; the 52-suite CI passed.

## Previous continuation: whole-closure separation, vertex symmetry, and finite semantic audit barrier

[CLIQUE_CLOSURE_AND_FINITE_AUDIT_BARRIER.md](CLIQUE_CLOSURE_AND_FINITE_AUDIT_BARRIER.md) applies the classical Lovasz-theta/Tardos barrier to the entire monotone closures of the source sets: the positive closure is all graphs containing K_k, and the negative closure is all (k-1)-colorable graphs. Theta's sandwich and the edge-count correction give total globally monotone uniform-P separators. A reduction of an NP-hard language to that closure promise would itself imply P=NP. This is not an unconditional impossibility claim.

Two monotone separators disagree on K_(k-3) joined to C5 and padded with isolates; exact rational certificates bound theta(complement) between k-4/5 and k-3/4. Two nonuniform thresholds separated from all possible theta values also yield exactly vertex-invariant total monotone polynomial-size families disagreeing on that graph. The threshold advice is nonuniform; the uniform compensated approximation is not asserted to preserve symmetry. These families refute generic whole-closure/monotonicity/symmetry-based conversions whose outputs meet established source lower-bound hypotheses, not a full-CLIQUE-specific converter.

There are at least **2^(n-k-2)** labeled maximal K_k-free graphs with clique number k-1 and chromatic number k, from an anchor clique joined to a complete C5 blow-up. For any finite exact full-CLIQUE transcript with M distinct graphs, an unqueried maximal gap H can be made a false positive by patching the total monotone closure separator with upward guards and downward-exclusion clauses. The patch preserves both whole closures and every transcript answer, with size <=s0+N+2+(M+1)*(N+1). Hence deterministic polynomial-query adaptive output-only audits do not certify full CLIQUE against all polynomial-size monotone closure-separator families. The patch uses nonuniform advice and need not preserve symmetry, meet a separately imposed smaller size cap, or fool all random seeds simultaneously.

Local verification passed 3,208 closure cases, 119 maximal gap graphs, 2,101 maximality checks, 44 rational theta certificates, 75 grid fixtures, and 36 actual patch constructions (864 adaptive answers and 671,744 cube values). The 50-suite run on `86c17fc` [passed](https://github.com/ornab74/p-vs-np/actions/runs/48489457174); this continuation preserves that checkpoint and adds the 51st suite. No unrestricted representation theorem or P versus NP solution follows.

## Previous continuation: uniform guarded approximation and adaptive-fixing barriers

[Uniform guarded sunflower approximation](UNIFORM_GUARDED_SUNFLOWER_APPROXIMATION.md) extends the finite directional sunflower method to a supplied mixed graph/oracle monotone DAG. Each approximating term is a clique indicator paired with a monotone function of oracle variables. The construction may factor identical vertex supports by OR-ing their guards, and prunes sunflowers only among terms with the same guard. For W the maximum number of distinct guard groups before pruning at any gate, the directional exceptional graph sets have probability at most A_W=s*(W*M)^2*a and B_W=s*(W*M)^2*r^p/rho. These exceptional sets work **simultaneously for every oracle assignment**, including graph-dependent choices. The count involves no separate 2^R factor, but W may itself be enormous. For a robust source CLO, locality obeys mu>=max(0,1-A_W)*max(0,eta-B_W) by choosing an accepting labelled term at each good positive and transferring its guard to negatives outside the original oracle union. In the explicit source regime n>=2^256, 5<=k<=n^(1/4), ell=floor(sqrt(k)), p=ceil(10*sqrt(k)*log_2(n)), locality<=1/16 forces **s*W^2>n^(ell/16)**. At fixed polynomial s this requires superpolynomial guard width. This is not just a count of minimum oracle support labels: a pure oracle subcircuit with exponentially many supports can be represented by one guard after exact same-support factoring.

The note gives two explicit limitations. First, the mixed product of m groups of r0 disjoint matching edges, AND_i OR_j(x_(e_ij) AND y_ij), has O(n) nodes but exactly r0^m guard groups in the canonical scheme if 2m<=ell. On pure-clique inputs with one selected edge per group and oracle assignments selecting one per group, its communication matrix is an identity of order r0^m; any exact OR of separated graph/oracle factors needs that many terms. This yields n^Omega(sqrt(k)) exact separated-term cost for suitable m,r0, without claiming that the example is a robust source separator. Second, ordinary sunflower approximation after fixing y in OR_i(x_(e_i) AND y_i), for a matching, ell=2 and M=2*(p-1)^2, has error zero when at most M edges are selected and at most q^(-(M+1))/rho otherwise. Yet the graph-dependent assignment y_i(v)=1[v_(e_i)=0] makes its negative gain tend to one for p=ceil(n^xi), 0<xi<3/8. This exposes the quantifier gap between individually small errors and simultaneous error control; the example can be appended as a redundant reachable branch to a robust source CLO with unchanged locality using empty positive promises. No small robust base is asserted.

The standalone local checker passed 144 mixed DAGs, 40 robust source CLOs, 11,698,016 gate/oracle-vector evaluations, 101,464 source pairs, 6 adaptive matching domains (67,208 onto colorings), and 9 mixed product circuits (5,271 diagonal-matrix entries). The preceding 49-suite CI on `3463c97` passed. The new manifest contains **50 suites**. These proofs establish restricted approximation criteria and counterexamples, not the required unrestricted conversion or P-versus-NP separation.

## Previous continuation: oracle-frontier abstraction, mixed-gate budgets and a joint-profile barrier

[Oracle frontier abstraction](ORACLE_FRONTIER_ABSTRACTION.md) replaces any fixed encountered cut of a supplied robust CLO by independent new oracle inputs, using the original least-positive and greatest-negative values at each cut gate as its new promise sides. It preserves robustness and never increases source-inclusive node count. Its new oracle union is contained in the original union E together with pairs having an oriented witness among the ordinary graph inputs in the abstracted cones. The resulting locality is at most mu+Pr[W(S(F)) minus E]; this additional term can be necessary. A complete oracle-to-output cut of cardinality f leaves at most f new oracle inputs. The pure-oracle frontier therefore has no locality cost, even with shared-DAG preprocessing; this special case is implicit in the Krajicek--Oliveira oracle-composition identities.

For fixed polynomial-size exponent a>=0, 0<xi<3/8 and growing 5<=k<=n^(1/4), a supplied source CLO of size <=n^a has a lower bound f>=n^xi/4+log_2(3/8) on every complete oracle cut satisfying mu+t*alpha(n,k)<=1/16, where t is the number of graph inputs in its abstracted cones and alpha is the exact single-edge witness probability. In particular the same lower bound holds for the pure-oracle frontier at locality <=1/16. There is no bound on either original overlap parameter.

The same note derives four shared-DAG syntactic certificate budgets. If O and A count oracle-dependent OR and AND gates, and O2 and A2 count those with both children oracle-dependent, deterministic sufficient supports can be chosen with |K|<=A2+1, |Z|<=O2+1, at most 2^O positive labels and at most 2^A negative labels. Combining the source mass bounds gives O>=Hplus, A>=Hminus, (A2+1)log_2(R+1)>=Hplus and (O2+1)log_2(R+1)>=Hminus, with Hplus=(floor(sqrt(k))/16+3/4)*log_2(n)+log_2(3/4) and Hminus=n^xi/4+log_2(3/8). After pure-oracle compression these are all counts of genuinely mixed internal gates. They are restricted structural lower bounds, not a proof that arbitrary circuits have narrow frontiers.

[Joint certificate compatibility](JOINT_CERTIFICATE_CONSTRAINTS_BARRIER.md) proves a precise limitation of the abstract-profile route. On the actual source hard sets for growing k<=n^(1/4), independent uniform fixed-cardinality labels followed by simultaneous Hoeffding bounds yield deterministic K,Z maps with R=64*k*ceil(sqrt(n))=O(n^(3/4)), collision locality between 1/256 and 1/16, positive cells of mass <=A0=n^(-floor(sqrt(k))/16-3/4) and negative cells <=B0=2^(-n^(2/5)). For every oracle index set T, Pr[K subset T]>=n^(-1/4) implies Pr[Z disjoint T]<=B0, and Pr[Z disjoint T]>=1/4 implies Pr[K subset T]<=A0. The exact union-antichain extension realizes these labels as the unique sufficient subsets of the forced oracle supports of an actual robust CLO. Its outer size is not bounded polynomially. Thus the two cut/profile inequalities alone cannot force a superpolynomial oracle universe. An additional counting argument shows that the specified random positive slices can require superpolynomial size to realize exactly; it is not an explicit NP circuit lower bound or a bound on all robust realizations of the promises.

The combined standalone local verifier passed 1,200 frontier abstractions, 9,600 hard-input certificates, 5,602 exact support/cut checks and 12 actual source DAG extensions (131,840 oracle-vector evaluations). The preceding full 48-suite GitHub Actions run on `93d1f1c` succeeded, including both restored verifiers. The configured manifest now has **49 suites**. The asymptotic claims follow from the written proofs, not finite experiments. The unrestricted representation theorem and P versus NP remain open.

## Previous continuation: negative rejection saturation and negative-overlap lower bounds

[Negative rejection saturation](NEGATIVE_REJECTION_SATURATION.md) improves the ordinary-monotone directional approximation theorem by extracting a maximal vertex-disjoint family of indicators from its approximating clique DNF. If positive acceptance is at least gamma>A (the positive directional error), the family has at least ceil((gamma-A)*n/(ell*k)) disjoint terms; their failures are independent before onto conditioning. This bounds negative rejection by the directional negative error plus r raised to that family-size bound divided by the onto probability (with r capped at one).

For fixed a0>=0, any fixed 0<xi<3/8, and growing k<=n^(1/4), ordinary monotone circuits of size <=n^a0 that accept >=n^(-1/4) positive probability reject <=2^(-n^xi/4) negative probability for all sufficiently large n. The proof chooses a fixed indicator width depending on a0,xi and increases the sunflower parameter to ceil(n^xi). There is also an explicit size regime n>=2^256, 5<=k<=n^(1/4), ell=floor(sqrt(k)), s<=n^(ell/16) with negative rejection bound 2^(-n^(3/16)/4).

For every pair of accepting/rejecting selectors K,Z of a supplied robust CLO, fix any oracle index subset W to zero and its complement to one. The saturation theorem implies that if Pr[K disjoint W]>=gamma, then Pr[Z subset W]<=b, where b is the corresponding negative rejection bound. Hence every collision-free rectangle with positive mass >=gamma has negative mass <=b. In particular, negative cells of mass >b have combined mass <=mu/(1-gamma). At locality <=1/16, the polynomial-size regime forces **at least (3/8)*2^(n^xi/4) rejecting-support labels to cover half the negative mass**, and at least 15/16-o(1) of the negatives need Omega(n^xi/log n) oracle zeros even in minimum sufficient supports. These results use no positive-overlap restriction.

The explicit regime yields a new negative-overlap size alternative: if each negative belongs to at most e used oracle promises, then either s>n^(ell/16) or e*log_2(s+1)>=n^(3/16)/4-1. In particular e=o(n^(1/16)/log n) forces superpolynomial size for growing k. The polynomial-size theorem also excludes negative-overlap budgets O(n^c) for any fixed c<3/8, even if only half the negative mass has such small sufficient supports. These are restricted-model theorems, not an unrestricted CLO or Boolean circuit lower bound.

**Repository correction:** the previous 47-suite CI run [48382385238](https://github.com/ornab74/p-vs-np/actions/runs/48382385238) completed with 45 passes; two older verifier files were absent from that commit, together with their two standalone reports. All four files are restored byte-for-byte from commit `0581aaf9139e5d54ae70edab6063d66611b01e45`. The new standalone saturation checker passed 1,254 indicator families, 288 ordinary DAGs, 270 sunflower replacements, 30 source CLOs, 660 fixed guards, 4,467 label checks, 12,832 counting inequalities, and 32 parameter-arithmetic cases. The manifest now contains **48 suites**. General proofs, not finite checks, establish the stated theorems. The unrestricted representation theorem and P versus NP remain open.

## Previous continuation: negative-profile concentration and sharp graph-input locality

[Negative-profile sampling](NEGATIVE_PROFILE_SAMPLING_BOUND.md) proves a new concentration bound for every pair of accepting/rejecting certificate selectors of a supplied robust source CLO at locality at most 1/16. Using an AND of weighted, without-replacement sampled fixed guards, the finite theorem forces every collection carrying at least half of the negative probability to have at least ceil(h/(8 theta)) labels, when the directional theorem at size h(s+1) has positive bound A<2^(-(h+1)) and negative threshold 1-theta with 0<theta<=1/8. In the explicit source range, for fixed s<=n^a and ell=ceil(8(a+4)), k>=16 ell^2, this yields **at least k floor(log_2 n)/(16 ell^2) distinct negative-support labels** to cover half the negative mass. This is Omega_a(k log n), with consequences for negative support entropy and predominantly singleton rejecting supports. It needs no overlap assumption and uses the previously proved finite directional approximation bound, not the unsupported stronger journal exponent.

[Sharp graph-input locality floor](SHARP_GRAPH_INPUT_LOCALITY_FLOOR.md) determines the asymptotically optimal obstruction from reading only t distinct ordinary edges. For growing k<=n^(1/4) and lambda=t*k/[n(n-1)] bounded, the minimum over all t-edge read sets of the source probability of seeing no oriented witness is exp(-lambda)+o(1), uniformly. The proof uses a degeneracy ordering for induced read graphs, Jensen/Markov bounds, and fixed-size random read sets with exact first and second witness moments; onto conditioning is accounted for. The earlier singleton guard construction attains the floor with unbounded outer size. At any fixed target 0<tau<1 the minimum required number of read edges in that unrestricted-size CLO model is (ln(1/tau)+o(1))*n(n-1)/k, so at tau=1/16 the coefficient improves from 15/16 to ln 16. This closes the read-set-only asymptotic optimization, not the polynomial-size construction problem.

The combined new checker passed locally on 1,004 robust DAG/collection/threshold cases, 702,112 exact stopped sampling transcripts, 33,860 exact proper-coloring cases and 1,576 graph read sets. The current full manifest has **47 suites**. The written proofs, not the finite tests, establish the mathematical conclusions. The full-function unrestricted representation theorem and P versus NP remain open.

## Previous continuation: two-sided oracle certificates and unread-graph locality

[Bidirectional oracle certificates](BIDIRECTIONAL_ORACLE_CERTIFICATES.md) prove that any supplied robust CLO on separate antichains can shrink **both** positive and negative promise sides without adding gates: choose sufficient accepting sets K(u) and rejecting zero sets Z(v), and its new locality is exactly `nu=Pr[K(u) intersects Z(v)]<=mu`. Positive overlap becomes |K(u)|, negative overlap |Z(v)|. Two exceptional oracles cap positive and negative overlap at d+1 and e+1 with just four additional source-inclusive nodes; the exact locality is `nu_low+delta_+ +delta_- -delta_+delta_-`. Minimum-cardinality choices on the two sides need not minimize collision locality. The existing source theorem implies `R*nu>=1/16` for every such selector pair when the supplied CLO is below its stated size threshold.

[Unread-graph locality floor](GRAPH_INPUT_LOCALITY_FLOOR.md) proves, independently of the sunflower or A_d lower bounds, that the promise-rectangle union must contain **every** hard pair with no oriented witness among the ordinary graph inputs actually read by the outer monotone circuit. This is sharp at unrestricted circuit size using explicit singleton-positive guard CLOs. For source pure-clique x onto-coloring hard pairs and t distinct read edges, exact counting gives `mu>=max(0,1-t*alpha,(binom(n,2)-t)*beta)`, where `alpha=k(k-1)/(n(n-1))*Onto(n-1,k-1)/Onto(n,k-1)` and `beta=k(k-1)/(n(n-1))*(k-1)!*(k-1)^(n-k)/Onto(n,k-1)`. Thus source locality <=1/16 forces `t>=15n(n-1)/(16k)`, independent of oracle count, depth, and overlap; zero locality forces all graph edges to be read.

The two new standalone standard-library verifiers passed locally: 453 robust guarded DAGs and 6,795 bidirectional clipping checks; 82,508 source hard pairs, 2,097 edge-support checks and 400 sharpness constructions. Both uploaded scripts match their locally tested Git blob hashes. The full manifest now has **46 suites**. This remains a restricted representation analysis: no full-CLIQUE unrestricted circuit to useful robust CLO conversion has been established, and P vs NP remains open.

## Previous continuation: corrected source bound and accepting-support tails

[The new proof and source-exponent audit](ORACLE_SUPPORT_SPARSIFICATION_AND_EXPONENT_AUDIT.md) identifies a meaningful disagreement: the **2018 journal CLO theorem statement** prints `n^{Omega(sqrt(k/d))}`, but its displayed **proof** and the later **2019 revised arXiv theorem** support only `n^{Omega(sqrt(k)/d)}`. The earlier upgrade of the KW Bob-branching consequence was therefore **withdrawn**. For logarithmic-depth low-defect descents the supported bound is `B>=0.5 log_2(k)-O(1)`, rather than the unsupported coefficient one. The exact universal-scan depth identity remains unchanged. The source's `e^d*s` notation uses e for **oracle count**, not Euler's constant.

The positive result is a **no-extra-gate accepting-support sparsification**: given any choice of a sufficient subset K(u) of forced oracle ones for each positive, restrict each oracle's positive promise to those u which choose it. The supplied DAG remains robust, oracle union locality cannot increase, and overlap on u becomes exactly |K(u)|. To clip support at d>=1, one exceptional oracle on the high-support positives × all negatives gives robust A_d with size at most s+2 and exact locality `nu_K+zeta_d<=mu+Pr_U(|K(u)|>d)`.

Combining this with the existing explicit directional source bound yields a stronger **high-probability** result for minimum accepting supports. If `n>=2^256`, `5<=k<=n^(1/4)`, `ell=floor(sqrt k)`, `s<=n^(ell/16)`, and `mu<=1/16`, then for R used oracles and any d,

```
Pr_U[w_*(u)<=d] <= min(1, 1/4 + (sum_{j<=d} binom(R,j))*n^(-ell/16-3/4)).
```

For any fixed exponent a and s<=n^a with growing k, d=floor(ell/[64(a+1)]) gives `Pr_U[w_*>d]>=3/4-n^(-3ell/64-3/4)`. Thus **almost three quarters** of positive source cliques need Omega(sqrt k) oracle ones *actually sufficient for acceptance*; this is not merely raw promise overlap. It still does not construct a useful CLO from unrestricted full CLIQUE circuits.

The new [finite verifier](tools/verify_oracle_support_tail.py) passes locally on 840 random robust mixed-support domains, 3,360 clipped variants, 1,258 nontrivial mixed tails, a real finite CLIQUE source domain, and 19,974 independent exact rational quantile checks. The configured runner now has **44** suites. Corrected ledger entries are T7bx, T7cc, and T7ce--T7ci. Neither finite checks nor these restricted-model theorems prove P!=NP.

## Superseded checkpoint: journal-statement exponent and exact zero-defect scan depth

**Historical claim withdrawn:** This checkpoint incorrectly upgraded the cited KO exponent to `sqrt(k/d)` using its 2018 journal statement. The journal proof and revised 2019 version support only `sqrt(k)/d`. The corrected transcript consequence is `D+1=Omega((sqrt(k)/2^B) log n)` and `B>=0.5 log_2 k-O(1)` for logarithmic-depth, low-defect descents. The exact worst-case universal-scan depth and Bob-count identities below remain proved; see [the source-exponent audit](ORACLE_SUPPORT_SPARSIFICATION_AND_EXPONENT_AUDIT.md).

For any fixed order of all `N=binom(n,2)` graph edges, the universal zero-defect scan has **exact** worst-case `D=N+binom(k,2)` and `B=binom(k,2)` on the pure-clique versus onto-multipartite source hard sets. A clique containing the last ordered edge and a negative coloring colliding only that edge attain equality. This precisely exhibits the huge transcript cost concealed by the scan's linear DAG size, for every fixed ordering.

The new verifier passed locally on **680,000 full hard pairs across 768 edge orderings**, 400 explicit large witnesses and 120 exponent comparisons, with the code compiled. The configured full manifest now contains **43** suites. The current unrestricted conversion remains open; mathematical tests are not a proof of `P != NP`.

## Previous continuation: two no-go theorems and a full-domain proof obligation

[Natural KW consistency barrier](NATURAL_KW_CONSISTENCY_BARRIER.md) proves that, on the source CLIQUE product measure and n>=2k, a single negated graph-edge leaf creates **more than 3/8** feasible-leaf error under the cheap natural 1/0 consistency set. In the explicit small-size source regime every NNF hard-set separator requires a negated leaf, so this cheap consistency cannot supply low-error protocols. Exact reached-path membership avoids that error but needs at least ceil(log_2 A) deterministic communication at a matching-prefix continuation, with A=sum_{j<=min(m,floor(k/2))} binom(m,j), which is Omega(k log n) in the growing source regime. Neither claim excludes a new third consistency predicate.

[Off-promise SAT reduction barrier](OFF_PROMISE_REDUCTION_BARRIER.md) constructs an exact polynomial 3SAT-to-CLIQUE reduction with k=m and n=(3m+3)^4 whose entire graph-image avoids both the source pure-clique and onto-multipartite hard sets. A disjoint K2 marker and isolate preserve SAT equivalence. Two polynomial unrestricted circuit families agree on **every source hard input** but disagree on **every reduction output**, so hard-pair-only correctness cannot imply the full-domain behavior needed for an unrestricted NP circuit lower bound. This does not refute a compiler using the full CLIQUE function, which remains open.

Both new standard-library verifiers were run locally, with exact file hashes and coverage recorded in [verification](verification/README.md). The full manifest now contains **42** finite regression suites. The outstanding obligation is still a full-function graph-sensitive transformation whose robust CLO size, locality and overlap jointly meet a published lower bound, or a genuinely different unrestricted lower-bound method. Passing finite tests does not establish P != NP.

## Previous continuation: exact KW transcript unfolding and a depth--defect bound

[KW transcript unfolding](KW_TRANSCRIPT_UNFOLDING.md) turns the actual deterministic KW protocol transcript tree of any supplied NNF hard-set separator into a **robust** monotone CLO. With D the maximum reached descent depth, L the number of terminal transcripts and R the reversed terminals, it has `<=2L-1<=2^(D+1)-1` nodes, `R<=2^D` local oracles and oracle union exactly the reversed-pair relation. The positive oracle overlap is at most `2^B`, where B is the maximum number of Bob/AND choices on a reached path. This is the classical KW protocol-to-formula principle with explicit oracle leaves, not an unrestricted polynomial compiler.

In the explicit source CLIQUE distributional theorem's range, a supplied deterministic NNF descent must satisfy **either** `2^(D+1)-1>L0` **or** `2^D*delta>=1/16`, where `L0=n^(floor(sqrt(k))/16)` and delta is its reached-path defect. Thus zero defect forces `D>log_2(L0+1)-1`, or Omega(sqrt(k) log n) for growing k. The published A_d theorem supplies a further Bob-branching tradeoff when delta<=1/16. The universal zero-defect scan has small DAG size but may have long depth and enormous transcript count; no contradiction or unrestricted P vs NP result follows.

The new standalone verifier passed locally on 18,291 exhaustive hard-domain cases (61,535 hard pairs), 474 seeded shared-DAG cases (8,989 pairs), and two explicit reversed-leaf overlap regressions. The updated source manifest contains **40** finite suites; [the evidence guide](verification/README.md) distinguishes standalone local checks from the full CI result.

## Previous continuation: exact matching-prefix complexity and rectangle gluing

[Matching-prefix reachability and glue](MATCHING_PREFIX_REACHABILITY_AND_GLUE.md) gives a direct source-domain calculation: for m disjoint scanned edges, `2m+k<=n`, the continuation reach relation has exact rectangle-cover number and real/nonnegative rank `A=sum_{j<=min(m,floor(k/2))} binom(m,j)`, with `A` distinct row and `2^m` distinct column neighborhoods. Its full-product superset adds at most `mk/[n(n-1)]` mass. The note also constructs robust CLOs from routing-closed arbitrary feasible rectangle families with size at most the state count plus the monotone glue cost, and proves the latter can be superpolynomial even for a polynomial cover with literal signals. Neither result supplies the unrestricted representation theorem.

The standalone new verifier passed locally: 56 matching-prefix domains, 93,692 canonical pairs, 419,770 source mass pairs, 937 incidence systems, and 1,276 actual routed DAG constructions. The updated manifest contains 39 suites. The full prior local report remains historical; see [verification evidence](verification/README.md).

## Previous result: zero reached-path defect is not a usable invariant

[ZERO_KW_DEFECT_SCAN_BARRIER.md](ZERO_KW_DEFECT_SCAN_BARRIER.md) proves a linear-size, function-preserving scan wrapper for any NNF circuit separating a monotonically separable hard pair. Its deterministic descent always returns the first correctly oriented coordinate. Even the minimum reached-path defect over equivalent representations becomes zero with additive `3N` overhead.

On the original CLIQUE hard sets, a polynomial-size edge-density separator has zero defect after wrapping but cannot have a polynomial-size robust zero-locality CLO in the growing source regime. This refutes the generic T7f implication, including redesigned separators. It does not refute a theorem specifically about circuits for the full CLIQUE function or establish an unrestricted lower bound. Both reachability-neighborhood widths of the density scan family must exceed `sqrt(L_0/(2s))` by the preceding exact compiler and source distributional lower bound.

The standalone scan verifier passed locally; that checkpoint had 38 suites. The previous 36-suite full local report remains historical. Separate local reports and remote CI evidence are described in [verification/README.md](verification/README.md).

## Previous continuation: exact KW reachability compiler

- [Proof and obstruction](KW_REACHABILITY_COMPILER.md): a supplied deterministic NNF descent has an exact robust CLO compiler of size at most `2sW^2`, with `W` the maximum number of distinct nonempty reachability row (or column) neighborhoods. Its rectangle union equals the actual reversed-pair set.
- A linear-size, globally function-preserving tagged wrapper has exponentially small defect `2^(-t)` but requires at least `2^t/c` rectangles in any cover containing all reversed pairs with locality at most `c*2^(-t)`. It has exponential row and column widths. This is a representation-specific obstruction on a changed hard domain, not a source CLIQUE lower bound.
- The new standalone verifier passes locally. The manifest at that checkpoint contained 37 suites; the prior full 36-suite local report is retained unchanged. See [verification evidence](verification/README.md). The unrestricted conversion is still open.

## Previous checkpoint outcome

A supplied robust CLO now has a fully accounted positive-profile normal form:
its new positive oracle sides are disjoint, its new rectangle union is
contained in the original union, and its size is at most `M(s+3)-1`, where
`M` is the number of realized profiles after unused oracle inputs are removed.
The source lower bound forces that profile count to be large for a small
outer circuit. The conversion does not remove the profile-count cost.

The directional source estimate gives a stronger distributional constraint.
In the explicit regime, at least three quarters of positive probability must
be spread among accepting-support cells of mass at most
`n^(-ell/16-3/4)`. Every deterministic accepting-support selector has entropy
at least `(3ell/64+9/16) log_2 n`. This applies to a minimum-cardinality
selector too, and implies average minimum oracle-certificate load
`Omega(sqrt(k))` for polynomial-size robust source CLOs with growing `k`.

Optimizing a containment-preserving family of constant-fixed guards is also
now formalized. Its decision problem is NP-complete on explicitly listed
uniform one-hot domains, with an exact Set Cover optimum identity and an
explicit fixed-locality padding argument. Those domains have a different
ordinary separator of size `2m-1`, so this is a supplied-representation
optimization theorem, not a source CLIQUE circuit lower bound.

All four new results, their finite verifiers, the latest machine-readable
evidence, and the previous 32-suite evidence checkpoint are included in this
continuation. The central unrestricted representation implication remains
open. There is no numerical research-ranking rubric, and a verifier pass rate
does not measure completion of a P-vs-NP proof.

## Latest completed statements

| Topic | Current result | Scope or remaining condition |
|---|---|---|
| Positive-profile normal form | A robust CLO on separate antichains compiles to a robust `A_1` CLO with pointwise rectangle containment and size at most `M(s+3)-1`. | `M` counts realized profiles of used oracle inputs. Shared DAGs, empty profiles, zero-mass points, and the source-label convention are handled explicitly. |
| Source profile complexity | At source locality at most `1/16`, `M(s+3)>=n^{Omega(sqrt(k))}`. For fixed polynomial `s` and growing `k`, `M>=n^{Omega(sqrt(k))}` and `R_used>=Omega(sqrt(k) log n)`. | Uses the published source `A_1` lower bound. A polynomial number of oracle bits can still realize superpolynomially many profiles. |
| Profile mass and entropy | For each accepting-support selector, `nu=sum_T p_T beta_T<=mu`; heavy cells `p_T>A` have total mass at most `nu/c`. Any `m` labels cover at most `min(1,m A+nu/c)`, and `H>=max(0,1-nu/c) log_2(1/A)`. | `c=eta-B>0`; entropy requires `0<A<1`. The finite directional premise applies to each fixed ordinary guard. Empty supports are allowed. |
| Explicit source mass | When `n>=2^256`, `5<=k<=n^(1/4)`, `ell=floor(sqrt(k))`, `s<=n^(ell/16)` and `mu<=1/16`, at least `3/4` of mass lies in cells of mass at most `n^(-ell/16-3/4)`. | Entropy is at least `(3ell/64+9/16) log_2 n`. At least `ceil((3/4-delta)n^(ell/16+3/4))` labels are needed to cover mass `1-delta`, for `0<=delta<3/4`. |
| Average minimum certificate load | With `h_src=(3ell/64+9/16) log_2 n`, average minimum support size is at least `max(0,h_src/log_2(R_used+1)-1)`. | A positive entropy lower bound rules out zero used oracles. For fixed polynomial size and growing `k`, the average minimum load and average positive promise overlap are `Omega(sqrt(k))`. |
| Constant-cover complexity | Choosing at most `h` containment-preserving constant guards covering all positives is NP-complete, with exact optimum preservation from Set Cover. | Explicit uniform one-hot domains; hardness persists at any fixed positive rational locality cap. The compiler outputs a robust `A_1` CLO of size at most `t(s+3)-1`; finding an arbitrary different separator is a different problem. |
| Nonconstant profile transfer | Normalization extends back by monotonicity below onto refinements, with full-domain locality still no larger. Entropy uses the effective upper bound `mu_nc/r_ret`. | The three-quarter mass constant requires `mu_nc<=r_ret/16`. Conditioning cannot silently preserve the original numerical locality threshold. |

Proofs and executable constructions are in
[POSITIVE_PROFILE_NORMAL_FORM.md](POSITIVE_PROFILE_NORMAL_FORM.md),
[POSITIVE_PROFILE_MASS_BOUND.md](POSITIVE_PROFILE_MASS_BOUND.md),
[AVERAGE_ORACLE_CERTIFICATE_LOAD.md](AVERAGE_ORACLE_CERTIFICATE_LOAD.md), and
[CONSTANT_FIXING_COVER_COMPLEXITY.md](CONSTANT_FIXING_COVER_COMPLEXITY.md).

## Source distributional and symmetry checkpoint

The distributional premise previously left conditional in the oracle-fixing
route is now proved for the source CLIQUE measures in an explicit parameter
and size regime. A self-contained sunflower approximation argument gives
total conditional error at least `1/4` for ordinary monotone circuits of
size at most `n^(floor(sqrt(k))/16)`, when `n>=2^256` and
`5<=k<=n^(1/4)`. Consequently a robust source CLO in that size regime has
`R*mu>=1/16` and `s*mu>=1/16`, without an overlap assumption.

The supplied-small-base cleanup question also has sharper answers. A tagged
uniform-domain counterexample has a one-node accurate base but hard exact
monotone separation. On symmetric source domains, a false-positive-free base
can instead be amplified by OR-ing relabeled copies. A two-sided base can be
amplified when it has a useful acceptance gap over every negative orbit.
All-zero and all-one fixing yield necessary positive and negative-orbit
promise coverage conditions for small robust source CLOs.

The distributional bound concerns ordinary monotone circuits and the exact
source measures. It does not apply automatically to unrestricted circuits or
to the changed tagged distribution. None of these results constructs the
missing representation from an unrestricted small circuit.

The unrestricted separation `NP not subseteq P/poly` remains unproved. There is
no numerical ranking rubric or research-completion scorecard in the repository.
Finite verification pass rates and the status of mathematical implications are
reported separately.

### Completed statements at that checkpoint

| Topic | Current result | Scope or remaining condition |
|---|---|---|
| Finite distributional formula | For sunflower parameters `ell,p`, a size-`s` ordinary monotone circuit has positive error at least `1-A` or negative error at least `eta-B`, with explicit exact formulas for `A,B,eta`. | The directional approximation construction works for circuits already making errors. Negative loss is divided by the exact onto probability. |
| Source constant-error bound | Total conditional error is at least `1/4` for `n>=2^256`, `5<=k<=n^(1/4)`, and `s<=n^(floor(sqrt(k))/16)`. | Equal-prior error is at least `1/8`. The deliberately conservative explicit threshold is not an optimized finite-size claim. |
| CLO size-locality consequence | In that regime a robust source CLO has minimum rectangle-cover cost at least `1/4`, `R*mu>=1/16`, and after pruning unused oracles `s*mu>=1/16`. | No `A_d` assumption. Polynomial oracle count at constant locality can still satisfy this necessary inequality. |
| Nonconstant-measure consequence | With retained source mass `r_ret=P(onto given nonconstant)`, ordinary error is at least `r_ret/4`, and a robust original-domain CLO obeys `R*mu_nc>=r_ret/16` and `s*mu_nc>=r_ret/16`. | Same source parameter/size range. The stronger linear retained-mass factor uses the proved admissible-oracle extension before restriction, rather than squaring a full-domain error estimate. |
| Generic small-base barrier | A one-node ordinary base has error `2^(-t)` on lifted uniform antichain hard sets; a five-node robust CLO has one oracle and locality `4^(-t)`. Exact monotone complexity lies between the original value `L` and `L+4`. | With `t` equal to original input width, error is exponentially small in lifted width. The hard domain changes; the original source measure is not used. |
| One-sided symmetry cleanup | A base rejecting all negatives and accepting fraction `p>0` of positive-transitive `U` becomes exact using at most `ceil((ln(M)+1)/p)` relabeled copies. | `M` is the positive count. The construction first gives nonuniform circuit existence; explicit-domain greedy search does not give a succinct unrestricted compiler. |
| Positive promise coverage | All-zero fixing implies `1-kappa<=(s+1)(ln(M)+2)/(L+1)` on positive antichains with the symmetry property. | In the growing source regime, a polynomial outer circuit must cover all but `n^(-Omega(sqrt(k)))` of the positives with its promises. Coverage alone is not locality or overlap. |
| Orbitwise two-sided cleanup | A positive acceptance gap `gamma` over every negative orbit gives exact threshold amplification with `T=O(log(M)/gamma^2)` copies and size at most `T*s+2+2*T^2`. | Here `M` counts both hard sides. A tiny full negative orbit can have acceptance one despite small global false-positive probability. |
| Negative promise coverage | All-one fixing and an AND of relabeled copies imply that some negative orbit has promise-union coverage at least `1-(s+1)(ln(V_count)+2)/(L+1)`, truncated below at zero. | Negative antichains use literal promise sides; general domains require downward closures. A rare orbit prevents converting this to a global negative-mass bound. |

Proofs and executable constructions are in
[SOURCE_DISTRIBUTIONAL_MONOTONE_BOUND.md](SOURCE_DISTRIBUTIONAL_MONOTONE_BOUND.md),
[TAGGED_SMALL_BASE_CLEANUP_BARRIER.md](TAGGED_SMALL_BASE_CLEANUP_BARRIER.md),
[ONE_SIDED_SYMMETRY_CLEANUP.md](ONE_SIDED_SYMMETRY_CLEANUP.md), and
[ORBITWISE_SYMMETRY_AMPLIFICATION.md](ORBITWISE_SYMMETRY_AMPLIFICATION.md).

The distributional argument uses the classical directional estimates stated
in Krajicek--Oliveira, Lemmas 5--6, and writes out the sunflower mechanism,
conditioning and exponent estimates. It does not infer average-case hardness
from an exact-separation theorem alone. No novelty claim is made for the
approximation method, hard-slice padding, or symmetry amplification.

## Literal and shared repair checkpoint

| Topic | Current result | Scope or remaining condition |
|---|---|---|
| Source literal rigidity | A safe positive term contains every edge of its target clique; a safe negative clause contains every nonedge of its target source negative. Each useful certificate serves only one target. | Exact budgets for fresh unshared, independently safe DNF/CNF repairs. Negative-clause rigidity requires exactly `k-1` nonempty parts. |
| Sharing counterexample | A robust threshold CLO has one oracle, `mu<=2^(-2t-1)` and literal cut `tau_cost=t*binom(3t,t)>=t*3^t`, but an exact shared repair of size `O(t^3)`. | Uses `N=4t,k=2t,s=t` on adjacent Hamming layers. Individual certificates are rigid too; no CLIQUE conclusion follows from this threshold example. |
| Hard rare negative filters | For negatives monochromatic on `S`, every monotone filter accepting all positive cliques inherits residual `CLIQUE_{n-s+1,k}` hardness. Both named coloring measures have locality at most `(k-1)^(1-s)`. | Allows arbitrary DAG sharing. The superpolynomial bound uses the residual source parameter range. Does not assert a cheap base circuit making exactly these errors. |
| Exact actual-error optimization | Choosing constants below a supplied exact rational actual-error threshold is NP-complete for explicitly listed robust CLOs, already with uniform measures, one-hot hard inputs and `A_1`. | The Vertex Cover reduction gives `error=uncovered_edges/m+selected_vertices/[n(m+1)]`. This is distinct from minimum-cut certificate optimization, equivalent-circuit minimization, and constant-additive approximation. |

Proofs and executable constructions are in
[CLIQUE_REPAIR_CERTIFICATE_RIGIDITY.md](CLIQUE_REPAIR_CERTIFICATE_RIGIDITY.md),
[SHARED_THRESHOLD_REPAIR.md](SHARED_THRESHOLD_REPAIR.md),
[MONOCHROMATIC_NEGATIVE_CLEANUP_HARDNESS.md](MONOCHROMATIC_NEGATIVE_CLEANUP_HARDNESS.md),
and [ORACLE_FIXING_OPTIMIZATION_COMPLEXITY.md](ORACLE_FIXING_OPTIMIZATION_COMPLEXITY.md).

The threshold example constructs actual shared DAGs. At width 64, its literal
cut is `36,077,582,618,352`, while the displayed shared repaired DAG has 50,052
nodes. This number is a constructed upper bound, not a minimum circuit-size
claim. Its large-width checks sample inputs; whole-cube correctness follows
from the proof and is exhaustively checked only on the small domains.

The earlier rainbow projection also gives rare positive families requiring
large standalone corrections that reject every source negative. Both signs
therefore have hard safe-repair examples, without relying on unshared term or
clause counts. This does not settle repair complexity when starting with a
specified small base circuit. The newer statements above address that
additional hypothesis with distinct generic and source-domain results.

## Oracle-fixing and exact-cleanup checkpoint

| Topic | Current result | Scope or remaining condition |
|---|---|---|
| Rectangle geometry | For a union of `R` rectangles of product mass `mu`, the minimum weighted vertex-cover cost satisfies `tau^2<=R*mu`. | Arbitrary finite nonnegative measures; no normalization or overlap assumption. Computed by an exact rational maximum flow. |
| Constant-oracle approximation | A robust CLO on separately antichain hard sides becomes an ordinary monotone circuit of no greater size with total conditional error at most `min(1,sqrt(R*mu))`. | The cut optimizes the rectangle-only certificate, which can be looser than the actual circuit error. Useful when `R*mu` is small. |
| Sharp fixing examples | Every constant assignment of a supplied DAG can have error `epsilon` at locality `epsilon^2/R`. | Another ordinary one-input circuit is exact; this establishes fixed-DAG sharpness only. |
| Closure qualification | A single original promise can have locality `4^{-(N-1)}` while forcing a whole coordinate function; either constant has error one. | General-domain bounds use forced-closure locality, which is one in this example. |
| Original-domain transfer | For nonconstant-coloring inputs, fixing gives error at most `min(1,delta+sqrt(R*mu_nc))`, with a stronger retained-mass form. | Robust restriction uses the existing extension lemma. Retained negative weights keep mass `r=1-delta`; no division by `r` is needed in the square root. |
| Exact cleanup | Positive terms and negative clauses repair the fixed circuit, giving size at most `s+N+tau_cost`. | Costs are positive Hamming weights and negative missing-bit counts. The optimum is for this repair certificate, not for arbitrary equivalent circuits. |
| Lower-bound consequences | Distributional hardness implies `R*mu>=epsilon^2`; an exact lower bound instead requires `s+N+tau_cost>=L_min`. | The source distributional premise is now supplied in the explicit latest regime. Neither consequence obtains an unrestricted representation theorem. |

Proofs and reference implementations are in
[RECTANGLE_VERTEX_COVER.md](RECTANGLE_VERTEX_COVER.md),
[ORACLE_FIXING_SIMULATION.md](ORACLE_FIXING_SIMULATION.md),
[ORACLE_CLOSURE_LOCALITY.md](ORACLE_CLOSURE_LOCALITY.md), and
[ORACLE_FIXING_EXACT_CLEANUP.md](ORACLE_FIXING_EXACT_CLEANUP.md).

The weighted cut is based on the classical maximum-flow/minimum-cut theorem.
The rectangle-density, fixing, closure and repair arguments are written out
with their exact hypotheses. No claim of novelty or of an unrestricted lower
bound is made for these elementary consequences.

## Previous robustness and guard-construction checkpoint

| Topic | Current result | Scope or remaining condition |
|---|---|---|
| Exact robustness | Test the least admissible oracles on positives and the greatest on negatives. These two families are necessary and sufficient. | A supplied monotone DAG and explicit hard sets; this does not synthesize a small representation. |
| Countermodels | Every failed extremal test returns a hard input and explicit admissible total monotone oracle functions causing failure. | The promise sets compactly represent the countermodel functions; they need not themselves have polynomial-size listings. |
| Complete DAG certificates | Canonical gate labels give a necessary and sufficient local certificate with shared nodes preserved. | General domains need upward/downward closure at oracle leaves. The original promise rectangles still define locality and overlap. |
| Source-domain specialization | The earlier literal-promise certificate is complete on the surjective CLIQUE hard sets. | Both hard sides are antichains. Larger nonconstant-coloring domains require the closure formulation in general. |
| Robust guard construction | A positive partition and guards give `D=OR_j(g_j AND y_j)`, with negative promise `{v:g_j(v)=1}`, positive overlap `A_1`, and exact weighted locality. | The CLIQUE specialization reproduces the published guard construction and its `n^{O_epsilon(sqrt(k))}` size bound. |
| Rainbow oracle hardness | A singleton rectangle has locality at most `(k/n)^s`, while any total monotone implementation inherits residual `CLIQUE_{n-s,k-s}` hardness. | The quantitative superpolynomial family lies in the cited residual lower-bound regime; this does not by itself construct a small outer CLO. |
| Guard-cover tradeoff | Equal-size covers have exact locality independent of cover count; mixed sizes satisfy an explicit weighted bound. At locality at most `1/16`, the displayed architecture has `n^{Omega(sqrt(k))}` active terms. | Applies in `5<=k<=n^(1/4)` under the source distribution. Counts this independent-oracle partition architecture, not arbitrary equivalent circuits. |

The proofs and executable contracts are in
[ROBUST_CLO_CHARACTERIZATION.md](ROBUST_CLO_CHARACTERIZATION.md),
[GUARD_CLO_CONSTRUCTION.md](GUARD_CLO_CONSTRUCTION.md),
[RAINBOW_RECTANGLE_HARDNESS.md](RAINBOW_RECTANGLE_HARDNESS.md), and
[CLIQUE_GUARD_COVER_TRADEOFF.md](CLIQUE_GUARD_COVER_TRADEOFF.md).

## Attribution and what changed

Krajicek--Oliveira's
[*On monotone circuits with local oracles and clique lower bounds*](https://arxiv.org/html/1704.06241v3)
already contains the CLIQUE antichain/extremal principle in Section 2,
Claims 1--2, the guard upper construction in Section 4, Lemma 2, and the
restricted-CLO lower bound in Theorem 2. These established results are credited
explicitly. Reproducing the upper construction is not presented as a new
unrestricted lower bound.

The earlier negative-filter projection uses that paper's Theorem 2 with no oracles
to inherit the residual ordinary monotone lower bound. The actual-error
optimization result reduces the standard NP-complete Vertex Cover problem,
called Node Cover in Karp's
[*Reducibility among Combinatorial Problems* (1972)](https://doi.org/10.1007/978-1-4684-2001-2_9).
The reduction, the projection, and the elementary threshold recurrence are
given explicitly; no novelty claim is made.

That checkpoint makes the general oracle contract explicit, turns robustness into
an exact finite checker with countermodels, proves the complete certificate
formulation, and supplies the stated residual projection and covering bounds.
It also distinguishes three oracle shapes that have different consequences:

| Oracle shape | What follows |
|---|---|
| Monochromatic anchor | An edge inside the anchor implements its promise. |
| Cleanup on `r` listed positive cliques | A shared ordinary monotone DNF implements the promises with `O(r*k^2)` overhead. |
| Rainbow rectangle with a large positive side | The promise can encode a residual monotone CLIQUE problem even when its rectangle has tiny measure. |

The guard construction combines rainbow promises into a correct outer circuit.
Its positive partition keeps overlap at one, but low locality requires many
active terms. The complete checker validates a candidate representation; it
does not remove this size cost.

## Earlier completed checkpoint

| Topic | Result and limitation |
|---|---|
| Formal language | Polynomial witness verification and a deterministic clause-compatibility NP-hardness reduction for the encoded variable-parameter language. |
| Positive-width affine hash | NP-complete at `d=m=1`, including a full-row-rank sentinel seed. The reduction chooses its seed; no random-seed or unique-witness hardness follows. |
| Exact pinning | Candidate and assignment masks are intersected with singleton choices. Empty masks represent contradictions at unchanged serialized width. |
| Witness extraction | A worst-case correct decider yields an original witness with at most `1+B+t*d` same-length queries on arbitrary inputs. The reference oracle enumerates witnesses. |
| Hybrid oracle elimination | A robust anchor-plus-`r`-positive-cleanup CLO becomes an ordinary monotone circuit of size `s+O(r*k^2)`. |
| Distribution transfer | Nonconstant-coloring locality at most `1/50` transfers below the source threshold `1/16`, with an admissible-oracle extension argument, in the source parameter regime. |
| Representation caveats | Equivalent circuits can have different KW path defects. Reached-path defect and feasible-leaf error need not agree. |

The old mask replacement could reopen a forbidden choice. The corrected
intersection and extraction proof are in
[FORMAL_LAYERED_LANGUAGE.md](FORMAL_LAYERED_LANGUAGE.md) and
[LAYERED_PINNING_ROUTE.md](LAYERED_PINNING_ROUTE.md). Positive-width hardness is
in [POSITIVE_HASH_HARDNESS.md](POSITIVE_HASH_HARDNESS.md), hybrid elimination in
[HYBRID_CLO_PROTOCOL_CONTRACT.md](HYBRID_CLO_PROTOCOL_CONTRACT.md), and the source
measure argument in [SOURCE_DISTRIBUTION_TRANSFER.md](SOURCE_DISTRIBUTION_TRANSFER.md).

The black-box syntax barrier rules out bounding NOT gates in the supplied
representation. It does not disprove a theorem constructing an equivalent small
circuit with few NOT gates. That function-level normalization remains open.

## Verification scope

The completed local run passed all 36 finite verifier suites, and all tools
compiled. The runner and each executed script match their recorded SHA-256
hashes. Reproduce the manifest with:

```bash
python -m compileall -q tools
python tools/run_verifiers.py --report verification/latest-results.json
```

The runner records each outcome, executed-script SHA-256, output and elapsed
time, and returns nonzero if any suite fails. GitHub Actions uses the same
manifest. The checks are finite reference checks, not asymptotic proofs.
The [latest JSON report](verification/latest-results.json) is committed, along
with the hash-checked [previous checkpoint](verification/checkpoints/18ccca371c4c73e9c147c0c8031879ca0236c422.json).
See [the evidence guide](verification/README.md) for their exact scope.

### New checks

| Suite | Checked finite scope |
|---|---|
| Positive-profile normal form | 10,912 tiny candidates, 2,117 actual robust normalizations, and 10,446 independently enumerated admissible oracle families; 4,096 full-cube pruning evaluations; exact pair containment, weights, source merging, and three nonconstant-domain extensions. |
| Profile mass and entropy | 2,401 actual source accepting-support selectors, including 2,145 strict locality refinements; 11 guards with exact finite directional parameters; conditioning, unused-oracle, empty-support and strict-threshold checks; 32 exact dyadic mass/entropy cases. |
| Average certificate load | 2,304 varying-profile shared-DAG cases and 70,800 independently evaluated constant vectors; eight source/zero-oracle cases and 118 further evaluations; 78 exact-rational subset distributions, 27 conditional source-parameter checks, and 11 rejected invalid inputs. |
| Constant-cover complexity | 441 covering incidence systems, all 3,354 constant vectors and 1,719 threshold checks; 12 padding cases with 114 further constants and 45 thresholds; actual optimal/profile-cover DAGs, exact Set Cover optima, source merging, containment, and 25 rejected invalid inputs. |

All four notes received independent proof and implementation review. The
average-load fixture initially requested singleton guards unsupported by the
shared source constructor; it was corrected to use valid guard sizes before
the completed run. Entropy logarithms in that verifier use an explicit
floating-point tolerance, while probabilities and mean loads are rational.
General inequalities and asymptotic statements rely on the written proofs.

### Retained distributional and symmetry checks

| Suite | Checked finite scope |
|---|---|
| Directional source approximation | Actual sunflower approximators on 90 ordinary DAG instances and 8,020 hard-graph evaluations; 368 truncation events and 24 replacements; 285 independently enumerated sunflower gains, including 225 sharp cases. Large-regime arithmetic avoids constructing huge coloring domains. |
| Tagged small base | 27 generic tagged pairs and six CLIQUE pairs; exact robustness, uniform errors and locality, minimum covers, and payload restrictions. All 20 three-bit monotone functions are lifted and restricted. Large cases construct only the five-node outer DAG and check width/exponent arithmetic. |
| One-sided symmetry | 18 small monotone/shared bases and 27 sound CLIQUE bases; 258 enumerated permutation tuples, 210 exact stopping bounds, and 22 robust zero-fixing examples. Full-cube and hard-domain checks are distinguished in the note. |
| Orbitwise symmetry | Exact orbit masses under onto and nonconstant measures, balanced permutation images, actual threshold and AND amplification DAGs, rational tail estimates, a rare-orbit obstruction, and general-domain closure qualifications. |

All four notes in that checkpoint received independent proof and implementation review. A tagged
verification-scope sentence was corrected to distinguish full-payload checks
from the larger hard-input checks. General asymptotic statements rely on the
written proofs and exact hypotheses.

### Retained literal and shared repair checks

| Suite | Checked finite scope |
|---|---|
| Source literal rigidity | Six source domains; 7,696 positive target/support pairs, 11,748 negative target/support pairs, 282 and 898 opposite-side omission witnesses, and all 144 repair families at `n=4,k=3`. Includes a non-onto counterexample. |
| Shared threshold repair | Eight small domains, all 656 cube inputs, and 1,344 omitted-literal witnesses. Constructs three larger DAG families at widths 16, 32 and 64, with exact arithmetic and 24 selected input evaluations. |
| Negative-filter projection | Six finite cases, 12 exact locality formulas, 12 weighted contraction/monochromatic-graph bijections, 23 positive projections, 582 onto-coloring projections, and 3,264 all-residual-graph clique-number identities. Includes non-prefix anchors, `s=1` and `N=k`. |
| Actual-error optimization | All 71 nonempty labeled graphs on two through four vertices, 1,068 constant assignments and 346 thresholds; 12 weighted instances, 216 assignments and 58 thresholds. Checks robustness, locality, exact error formulas, certificate gaps and a different easy exact separator. |

All four notes in that checkpoint were independently reviewed against their implementations.
The threshold review identified one missing explicit check for the zero-fixed
error set; that assertion was added before integration.

### Retained fixing and cleanup checks

| Suite | Checked finite scope |
|---|---|
| Weighted rectangle cover | 4,565 valid cases: 3,520 weighted rectangle families, 1,024 weighted cases covering every 3-by-3 graph, five degenerate cases and 16 sharp examples. Six invalid inputs are rejected. Checks flow, exhaustive vertex covers, whole-side orientations and the density inequality. |
| Constant fixing | 16 sharp examples with all 120 constant assignments; six actual guard DAGs with all 1,096 assignments; seven boundary/scope checks. Measures remain exact and unnormalized when supplied that way. |
| Closure and transfer | Seven cube gaps and 254 extremal identities; 20,576 single-rectangle checks, including 10,634 strict increases; 153 overlapping-union families; six actual robust-CLO integrations on the original domain. |
| Exact cleanup | 21 small hard-domain pairs, eight actual guard DAGs, five closure-cost examples and three invalid cases. The mixed repair example is checked on all 16 cube inputs and adds exactly three gates plus one input source. |

### Retained robustness and guard checks

| Suite | Checked finite scope |
|---|---|
| Exact robustness | 14,192 comparisons with independently enumerated global monotone oracle functions: 3,440 one-oracle and 10,752 two-oracle cases. All 11,236 failures have independently validated total countermodels. |
| Source antichains | 2,048 promise rectangles at `n=4,k=3`; checks exact forced-value behavior and the source-domain specialization. |
| Actual guard CLOs | 14 constructions under surjective and nonconstant coloring measures, including a mixed-family order regression; 999 worst-oracle hard-input checks and 6,691 additional pointwise oracle assignments. |
| Certificate integration | All 14 constructed guard DAGs pass the separate exact checker and closure certificate; all eight surjective cases also pass the literal-promise certificate. |
| Guard validation | Seven invalid-construction regressions and three arithmetic source-regime parameter checks. The parameter checks do not enumerate enormous circuits. |
| Rainbow projection | Six rectangle cases; 12 exact locality formulas; 48 positive projections; 93 surjective-coloring projections; 3,264 residual-graph identities; three arithmetic source-regime checks. |
| Guard covers | All 1,024 candidate-family subsets in a fixed canonical order at `n=4,k=3`; 809 covers; 962 exact mixed-size inequalities; four greedy-cover cases; three source-regime arithmetic checks. |

The guard-order regression is consequential: the same mixed family in reverse
order assigns different positive cells and changes exact locality from `19/25`
to `3/5`, while both constructions remain robust. The API therefore preserves
caller order instead of silently sorting the family.

### Retained extraction checks

The expanded extraction verifier checks:

- 98,304 exhaustive finite instances: 2,584 YES and 95,720 NO;
- 360,448 exact vertex-pinning witness-set comparisons;
- 131,072 exact assignment-pinning witness-set comparisons;
- nine additional targeted regression invocations;
- unchanged query width, graph, formulas and seed;
- containment in original masks, the query bound, and returned-witness validity.

Some targeted inputs overlap the exhaustive domains; these are not claimed to
be 98,313 distinct instances. Enumeration, truth tables and explicit hard-set
listings can be exponential. The tests establish the stated finite behavior;
the written arguments establish the general lemmas under their hypotheses.

## Remaining mathematical task

The central missing implication is still:

```text
small unrestricted circuit for the hard projection
  => small representation satisfying an applicable lower bound's hypotheses.
```

For the CLO route, that representation must include an actual monotone outer
DAG, robustness under every admissible oracle interpretation, polynomial total
size, and the required locality and positive-side overlap bounds. The current
guard construction supplies robustness, locality and overlap, but its size is
superpolynomial in the growing hard-parameter regime. A low-error cover alone
does not supply the missing polynomial circuit.

The published lower bound is `n^{Omega(sqrt(k)/d)}` under its stated locality,
`A_d`, and parameter hypotheses. Any proposed representation must also retain
a useful exponent after accounting for `d`. A protocol route must bound
consistency-set communication and every feasible bad leaf.

The approximation route now has a proved distributional premise on the source
measures. To use it for the main program one must still derive a robust
representation from unrestricted circuits with size in the stated range and
`R*mu<1/16`. The inequality alone does not exclude polynomial oracle count at
constant locality. A different distribution needs its own transfer argument.

The new normal form has the explicit cost `M(s+3)-1`; controlling that cost is
still necessary. The mass theorem shows that many support labels must carry
substantial aggregate probability, and their minimum accepting certificates
have average load `Omega(sqrt(k))` for polynomial-size low-locality source
families. These are constraints on a hypothetical compiler's output, not a
construction or a contradiction for unrestricted circuits. The eligible-cover
NP-completeness theorem concerns explicit general hard domains and cannot be
substituted for a source size bound.

Exact cleanup needs an explicit small repair or the proved symmetry conditions.
The tagged counterexample refutes a generic theorem even for an already-small
highly accurate ordinary base. The source distributional theorem instead
excludes such an ordinary base in its stated accuracy and size regime. Neither
result converts an unrestricted circuit into a monotone base. A large literal
cut still cannot by itself lower-bound arbitrary shared repair size.

The canonical ledger keeps T7b, T7f, T7ac and T10 open or unestablished. The
simulation and cleanup theorems start with a robust CLO; they do not discharge
the obligation to construct that representation from unrestricted circuits.
