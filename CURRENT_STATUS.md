# Current Research Status

Updated: 2026-12-09. This continuation starts from draft PR #1 at
`8bedcc75941b3b37109c9f68338854dcfb624a0c`.

## Outcome

The repository now has an exact robustness checker for a supplied monotone
circuit with local oracles, a complete finite DAG certificate, an executable
guard construction, and precise bounds on what that construction can achieve.
A rainbow-rectangle projection also shows why low locality alone does not make
an oracle inexpensive to replace with an ordinary monotone circuit.

The unrestricted separation `NP not subseteq P/poly` remains unproved. There is
no numerical ranking rubric or research-completion scorecard in the repository.
Finite verification pass rates and the status of mathematical implications are
reported separately.

## Latest completed statements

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

The new work makes the general oracle contract explicit, turns robustness into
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

The completed local run passed all 20 verifier suites, and all tools compiled.
Run the same manifest with:

```bash
python -m compileall -q tools
python tools/run_verifiers.py --report verification-results.json
```

The runner records each outcome, executed-script SHA-256, output and elapsed
time, and returns nonzero if any suite fails. GitHub Actions uses the same
manifest. The checks are finite reference checks, not asymptotic proofs.

### New checks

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

The canonical ledger keeps T7b, T7f, T7ac and T10 open or unestablished. The new
finite checker and restricted theorems do not discharge those obligations.
