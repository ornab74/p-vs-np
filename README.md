# P vs NP: locality audits and circuit lower bounds

This repository develops a research program connecting structured NP witnesses,
semantic audits, and restricted circuit lower bounds.

**The repository does not establish `NP not subseteq P/poly` or `P != NP`.**
The current results include exact language constructions, repaired witness
extraction, restricted-model transfer theorems, and explicit counterexamples to
several proposed bridges. The remaining unrestricted representation theorem is
recorded in the [theorem ledger](THEOREM_LEDGER.md).

## Start here

- [Current research and verification status](CURRENT_STATUS.md)
- [Canonical theorem ledger](THEOREM_LEDGER.md)
- [Formal layered language and corrected same-length extraction](FORMAL_LAYERED_LANGUAGE.md)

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

## Previous completed work

| Result | Reference |
|---|---|
| A supplied robust CLO on separate antichains has a positive-profile normal form with `A_1`, pointwise rectangle containment, no larger locality, and size at most `M(s+3)-1`. On the source CLIQUE domain at locality at most `1/16`, `M(s+3)>=n^{Omega(sqrt(k))}`. | [Positive-profile normal form](POSITIVE_PROFILE_NORMAL_FORM.md) |
| In the explicit source size regime, at least `3/4` of positive mass lies in accepting-support cells of probability at most `n^(-ell/16-3/4)`, where `ell=floor(sqrt(k))`. Every deterministic accepting-support selector has entropy at least `(3ell/64+9/16) log_2 n`. | [Profile mass and entropy](POSITIVE_PROFILE_MASS_BOUND.md) |
| For polynomial-size robust source CLOs with growing `k` and locality at most `1/16`, the average minimum number of forced oracle ones needed for acceptance is `Omega(sqrt(k))`. Average positive promise overlap is at least that large. | [Average certificate load](AVERAGE_ORACLE_CERTIFICATE_LOAD.md) |
| Choosing the smallest containment-preserving family of constant-fixed guards is NP-complete on explicit uniform one-hot domains. The Set Cover reduction preserves the optimum exactly, and hardness persists at any fixed positive rational locality cap. | [Constant-cover complexity](CONSTANT_FIXING_COVER_COMPLEXITY.md) |

The normal form gives a conversion with an explicit profile-count cost. The
entropy and average-load bounds constrain every accepting-support selector,
including a minimum-cardinality choice, so the conclusion is stronger than
merely counting profiles with negligible probability. The explicit mass regime
is `n>=2^256`, `5<=k<=n^(1/4)`, `s<=n^(ell/16)`, and `mu<=1/16`.
For fixed polynomial size and growing `k`, that size condition holds eventually.
All these statements start with a supplied robust CLO. The unrestricted
representation theorem remains open.

## Source distributional and symmetry checkpoint

| Result | Reference |
|---|---|
| The classical directional approximation method gives an explicit source CLIQUE distributional bound: total conditional error is at least `1/4` when `n>=2^256`, `5<=k<=n^(1/4)` and ordinary monotone size is at most `n^(floor(sqrt(k))/16)`. | [Source distributional bound](SOURCE_DISTRIBUTIONAL_MONOTONE_BOUND.md) |
| In that regime, a robust source CLO must satisfy `R*mu>=1/16` and `s*mu>=1/16`, without a positive-overlap assumption. | [Fixing consequence](SOURCE_DISTRIBUTIONAL_MONOTONE_BOUND.md#5-consequence-for-constant-fixing-without-an-overlap-assumption) |
| A generic tagged domain has a one-node base with exponentially small error and a five-node robust CLO, yet exact monotone separation retains the original hard pair's complexity. | [Small-base cleanup barrier](TAGGED_SMALL_BASE_CLEANUP_BARRIER.md) |
| A false-positive-free base accepting a noticeable fraction of symmetric positives can be amplified to exact separation by OR-ing permuted copies. Small robust source CLOs consequently need nearly complete positive promise coverage. | [One-sided symmetry cleanup](ONE_SIDED_SYMMETRY_CLEANUP.md) |
| A positive acceptance gap over every negative orbit permits exact threshold amplification; negative orbit masses explain why global error alone does not supply the gap. | [Orbitwise symmetry amplification](ORBITWISE_SYMMETRY_AMPLIFICATION.md) |

The source distributional premise is obtained from the directional estimates
in Krajicek--Oliveira's proof, with a self-contained sunflower construction
and explicit conditioning. Exact separation alone is not used to infer it.
The finite quantitative formula also applies outside the deliberately
conservative asymptotic threshold above.

The tagged counterexample changes the domain and measure. It refutes a generic
small-base cleanup theorem while the source bound excludes an already-small,
highly accurate ordinary monotone base in its stated regime. Symmetry gives
positive cleanup results under its additional pointwise or orbitwise
hypotheses. The unrestricted representation step remains open.

## Literal and shared repair checkpoint

| Result | Reference |
|---|---|
| On the source CLIQUE hard sets, every useful safe term needs its full clique, and every useful safe clause needs every nonedge of its negative. | [Literal repair rigidity](CLIQUE_REPAIR_CERTIFICATE_RIGIDITY.md) |
| An explicit threshold family has an exponential optimal literal-repair cut but a polynomial shared exact repair, even though individual certificates are rigid. | [Shared threshold repair](SHARED_THRESHOLD_REPAIR.md) |
| A rare monochromatic negative family requires a superpolynomial standalone monotone filter accepting all positive cliques; the projection lower bound allows arbitrary DAG sharing. | [Negative cleanup hardness](MONOCHROMATIC_NEGATIVE_CLEANUP_HARDNESS.md) |
| Optimizing the actual error of constant oracle assignments is NP-complete for an explicitly supplied robust CLO, even with uniform measures and `A_1`. | [Actual-error fixing complexity](ORACLE_FIXING_OPTIMIZATION_COMPLEXITY.md) |

These results distinguish a literal repair budget, the size of a shared
repair, and the actual error of a fixed supplied circuit. Minimum cut still
optimizes the rectangle-only certificate in polynomial time on explicit
domains. The NP-completeness result is for exact rational actual-error
thresholds on one-hot domains; it makes no CLIQUE-distribution or
constant-additive approximation-hardness claim.

The standalone CLIQUE repair lower bound does not assume a cheap base circuit
making those errors. The threshold counterexample shows why a large literal
budget alone cannot settle the shared-repair question. The unrestricted
representation theorem remains open.

## Oracle-fixing and exact-cleanup checkpoint

| Result | Reference |
|---|---|
| A union of `R` rectangles of product mass `mu` has a weighted vertex cover of cost at most `sqrt(R*mu)`, with no overlap assumption. | [Exact rectangle cover](RECTANGLE_VERTEX_COVER.md) |
| On separately antichain hard sides, fixing a robust CLO's oracles to constants gives an ordinary monotone circuit of no greater size and total conditional error at most `min(1,sqrt(R*mu))`. | [Oracle-fixing simulation](ORACLE_FIXING_SIMULATION.md) |
| General domains require forced-closure locality; the nonconstant-coloring domain has an explicit correction using retained negative weights without normalization. | [Closure and distribution transfer](ORACLE_CLOSURE_LOCALITY.md) |
| An explicit weighted cut selects positive terms and negative clauses that repair the fixed circuit exactly, with size at most `s+N+tau_cost`. | [Exact cleanup and its cost](ORACLE_FIXING_EXACT_CLEANUP.md) |

The approximation bound is useful when `R*mu` is small. The exact correction
requires a controlled repair cost; that cost can be exponential. These results
transform a supplied robust CLO and do not supply the missing construction from
an unrestricted circuit.

## Robustness and guard-construction checkpoint

| Result | Reference |
|---|---|
| Exact extremal oracle interpretations characterize robust correctness and produce countermodels when it fails. | [Robustness characterization](ROBUST_CLO_CHARACTERIZATION.md) |
| Local DAG certificates become necessary and sufficient when oracle-leaf labels use the appropriate closures. | [Complete DAG certificate](ROBUST_CLO_CHARACTERIZATION.md) |
| A partition-and-guard construction gives actual robust CLOs with `A_1` and exact locality; the CLIQUE specialization reproduces the published upper construction. | [Guard construction](GUARD_CLO_CONSTRUCTION.md) |
| One rainbow rectangle can have superpolynomially small locality while every total monotone implementation of its oracle is superpolynomially large. | [Rainbow oracle hardness](RAINBOW_RECTANGLE_HARDNESS.md) |
| Changing or mixing clique-guard covers cannot remove the `n^{Omega(sqrt(k))}` active-term cost in this architecture at locality at most `1/16`. | [Guard-cover tradeoff](CLIQUE_GUARD_COVER_TRADEOFF.md) |

The guard upper construction and its asymptotic rate are credited to
[Krajicek--Oliveira, Section 4, Lemma 2](https://arxiv.org/html/1704.06241v3).
The new notes supply exact contracts, reference implementations, and the stated
projection and covering arguments; they do not claim a new unrestricted bound.

## Previous completed checkpoint

| Result | Reference |
|---|---|
| Pinning intersects existing masks, so it cannot introduce a forbidden witness. | [Formal language](FORMAL_LAYERED_LANGUAGE.md), [pinning route](LAYERED_PINNING_ROUTE.md) |
| The chosen-seed affine language is NP-complete at positive hash width, even on a width-one full-row-rank slice. | [Positive-width hash hardness](POSITIVE_HASH_HARDNESS.md) |
| Anchor oracles and cleanup over `r` listed positive cliques can be eliminated from a robust CLO with `O(r*k^2)` overhead. | [Hybrid CLO contract](HYBRID_CLO_PROTOCOL_CONTRACT.md) |
| Local positive/negative set inclusions certify robust correctness while preserving DAG sharing. | [Hybrid CLO contract, Section 6](HYBRID_CLO_PROTOCOL_CONTRACT.md#6-a-sufficient-rectangle-certificate-preserving-dag-sharing) |
| The repository's nonconstant-coloring measure transfers quantitatively to the published surjective-coloring lower-bound measure. | [Distribution transfer](SOURCE_DISTRIBUTION_TRANSFER.md) |
| KW path defect and feasible-leaf error are distinct; the regression suite checks explicit examples. | [Hybrid contract](HYBRID_CLO_PROTOCOL_CONTRACT.md), [KW verifier](tools/kw_orientation_defect.py) |

## Reproduce the finite checks

The verifiers use Python 3.10 or later and the standard library; CI uses 3.12:

```bash
python -m compileall -q tools
python tools/run_verifiers.py
```

To also save machine-readable results, including each executed file's SHA-256:

```bash
python tools/run_verifiers.py --report verification/latest-results.json
```

The same runner is used by [GitHub Actions](.github/workflows/proof-audit.yml).
It runs 38 finite verifier suites and exits unsuccessfully if any suite fails.
The committed [latest evidence](verification/latest-results.json) includes
each script's exact hash, output, result and runtime; the
[evidence guide](verification/README.md) explains the preserved earlier checkpoint.
The pinning verifier covers 98,304 exhaustive small instances plus nine targeted
regressions, including pre-existing restrictions and affine hashes. Its decision
oracle enumerates witnesses; it is a reference checker, not a polynomial-time
SAT algorithm.

Passing these checks validates the tested finite cases. General statements rely
on their written proofs and exact hypotheses. No percentage of a P-vs-NP proof
is inferred from the pass rate or the number of ledger rows.

## Current research frontier

The central open task is to construct, from unrestricted small circuits, a small
representation compatible with a proved lower bound. A low-error set cover
alone does not construct a robust monotone circuit with local oracles.

The hybrid theorem shows that anchor oracles plus cleanup on polynomially many
listed positives already collapse to ordinary monotone circuits. Rainbow
rectangles have large positive sides and can carry hard monotone computations.
The guard construction combines such promises into an actual robust CLO, but
its low-locality size is superpolynomial in the growing hard-parameter regime.
The covering bound explains why changing guard covers within that architecture
does not remove the cost.

The missing result is a polynomial-size representation derived from
unrestricted small circuits. The complete robustness criterion can certify a
candidate; it does not generate one efficiently. A protocol route also has to
control consistency sets and every feasible bad leaf, not only the terminal of
one deterministic descent.

The source distributional premise for oracle fixing is now proved in an
explicit regime. The remaining approximation route would need a representation
derived from unrestricted circuits with size below that threshold and
`R*mu<1/16`. The product bound alone does not rule out polynomial oracle count
at constant locality. A bounded-overlap route must still meet the published
lower bound's separate hypotheses.

The profile normal form offers another explicit comparison: an `A_1`
representation of size at most `M(s+3)-1`. Its profile-count cost cannot be
discarded. The mass theorem strengthens this to a distributional obstruction,
and average minimum certificate load must grow as `Omega(sqrt(k))` for a
polynomial-size low-locality source representation. A successful unrestricted
compiler must account for these necessary conditions as well. Optimizing
eligible constant guards is already NP-complete on general explicit domains;
that computational statement is distinct from source circuit size lower bounds.

Exact cleanup still needs structure: a controlled literal budget, a compact
shared repair, or the proved symmetry conditions can suffice. The tagged
construction shows that an arbitrarily accurate small monotone base is not
enough on general domains. These results preserve the distinction between
source measures, changed distributions, and unrestricted Boolean circuits.

## Historical material

The original concatenated README manuscript is preserved unchanged in
[archive/README_2025-12-24.md](archive/README_2025-12-24.md). The numbered parts,
paper drafts, LightBeam files, notebooks and ZIPs remain research history; some
contain superseded or refuted claims. [MASTER_README.md](MASTER_README.md) maps
that historical material. [PROOF_AUDIT.md](PROOF_AUDIT.md) is the initial review,
whose local theorem IDs differ from the current ledger.

Use [THEOREM_LEDGER.md](THEOREM_LEDGER.md) for current theorem states and
[CURRENT_STATUS.md](CURRENT_STATUS.md) for the latest verification scope.
