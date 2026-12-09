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
It runs 16 finite verifier suites and exits unsuccessfully if any suite fails.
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

The latest hybrid theorem sharpens the choices: anchor oracles plus cleanup on
polynomially many listed positives already collapse to ordinary monotone
circuits. General cleanup rectangles with large positive sides may be more
expressive, but their robust correctness, number, locality, and overlap still
need a proof. A protocol route also has to control consistency sets and every
feasible bad leaf, not only the terminal of one deterministic descent.

## Historical material

The original concatenated README manuscript is preserved unchanged in
[archive/README_2025-12-24.md](archive/README_2025-12-24.md). The numbered parts,
paper drafts, LightBeam files, notebooks and ZIPs remain research history; some
contain superseded or refuted claims. [MASTER_README.md](MASTER_README.md) maps
that historical material. [PROOF_AUDIT.md](PROOF_AUDIT.md) is the initial review,
whose local theorem IDs differ from the current ledger.

Use [THEOREM_LEDGER.md](THEOREM_LEDGER.md) for current theorem states and
[CURRENT_STATUS.md](CURRENT_STATUS.md) for the latest verification scope.
