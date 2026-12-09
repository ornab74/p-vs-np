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

## Latest completed work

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
python tools/run_verifiers.py --report verification-results.json
```

The same runner is used by [GitHub Actions](.github/workflows/proof-audit.yml).
It runs 28 finite verifier suites and exits unsuccessfully if any suite fails.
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

The fixing theorem makes two possible follow-up obligations precise:
approximation needs both small `R*mu` and a separately justified distributional
lower bound, while exact simulation needs a controlled repair, supplied for
example by a polynomial literal-cost cut or an explicitly small shared DAG. A
published exact-separation lower bound does not automatically supply the
distributional hypothesis.

The latest results rule out treating those quantities interchangeably. Safe
literal rigidity does not prohibit sharing, rare exception families can still
have hard standalone repairs, and optimizing actual fixed-circuit error is a
different problem from computing the minimum-cut certificate. None of these
facts constructs the missing representation from unrestricted circuits.

## Historical material

The original concatenated README manuscript is preserved unchanged in
[archive/README_2025-12-24.md](archive/README_2025-12-24.md). The numbered parts,
paper drafts, LightBeam files, notebooks and ZIPs remain research history; some
contain superseded or refuted claims. [MASTER_README.md](MASTER_README.md) maps
that historical material. [PROOF_AUDIT.md](PROOF_AUDIT.md) is the initial review,
whose local theorem IDs differ from the current ledger.

Use [THEOREM_LEDGER.md](THEOREM_LEDGER.md) for current theorem states and
[CURRENT_STATUS.md](CURRENT_STATUS.md) for the latest verification scope.
