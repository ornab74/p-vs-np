# Current Research Status

Updated: 2026-12-09. This continuation starts from draft PR #1 at
`7fb618c9e0eda474c86319cba04fb8c0115962fc`.

## Outcome

The witness extraction now respects pre-existing restrictions, positive-width
chosen-seed hardness has an explicit proof, the hybrid oracle model has a
precise elimination theorem, and the probability measure has been aligned with
the published CLO lower bound.

The unrestricted separation `NP not subseteq P/poly` remains unproved. The
repository contains no numerical ranking rubric or prior numerical scorecard,
so no research-completion percentages are assigned here.

## Completed statements and their scope

| Topic | Current result | Scope or remaining condition |
|---|---|---|
| Language definition | Polynomial-time witness verification and a deterministic clause-compatibility reduction. | Variable-parameter encoded language. |
| Positive-width hash hardness | NP-complete at `d=m=1`, including a full-row-rank sentinel hash. | The reduction chooses a seed and makes its predicate redundant on valid witnesses; no random-seed or uniqueness claim. |
| Exact pinning | Candidate and assignment masks are intersected with singleton choices. | Empty masks represent contradictory restrictions at unchanged width. |
| Witness extraction | Polynomially many same-length queries recover a valid original witness. | Assumes a worst-case correct decider; the reference oracle is exhaustive. |
| Hybrid oracle elimination | Robust anchor plus `r`-positive cleanup CLO becomes ordinary monotone size `s+O(r*k^2)`. | Does not supply a transformation from unrestricted circuits. |
| DAG correctness certificate | Explicit nodewise positive/negative set inclusions suffice for robustness. | Constructing small useful certificates from arbitrary circuits remains open. |
| Source-distribution transfer | Nonconstant-coloring locality `1/50` transfers below the source theorem's `1/16` bound. | Uses `5 <= k <= n^(1/4)`, conditioning and a monotone-oracle extension argument. |
| Circuit representation checks | Equivalent circuits can have different KW path defects; path defect and feasible-leaf error differ. | Explicit small counterexamples, not a universal conversion theorem. |

Proofs and detailed assumptions are in
[FORMAL_LAYERED_LANGUAGE.md](FORMAL_LAYERED_LANGUAGE.md),
[POSITIVE_HASH_HARDNESS.md](POSITIVE_HASH_HARDNESS.md),
[HYBRID_CLO_PROTOCOL_CONTRACT.md](HYBRID_CLO_PROTOCOL_CONTRACT.md), and
[SOURCE_DISTRIBUTION_TRANSFER.md](SOURCE_DISTRIBUTION_TRANSFER.md).

## What was corrected

The old pinning operation replaced an existing allowed set with a singleton.
For an original assignment mask `{1}`, a trial choice `0` could therefore
create a new YES instance and produce a witness invalid for the original
input. Both transformations now use intersection. The exact-pinning proof and
finite verifier cover masks that are already restricted, including empty sets.

The earlier positive-width hardness entry left a broader question open than
the supplied hash family warranted. The family includes chosen seeds that
make the constraint redundant. The sentinel construction shows this even
without a zero matrix. Hardness under isolation promises remains separate.

The black-box syntax barrier has also been narrowed to its actual conclusion:
it cannot bound the NOT gates in the supplied representation. It does not
disprove the possibility of a theorem constructing an equivalent small circuit
with few NOT gates. That function-level normalization question remains open.

## Verification scope

The completed local run for this continuation passed all 16 verifier suites.

Run `python tools/run_verifiers.py` for the complete 16-suite manifest. The
runner records all outcomes and returns nonzero on any failure. With `--report`,
its JSON includes the executed script hashes, outputs and elapsed times.

The expanded extraction suite checks:

- 98,304 exhaustive finite instances: 2,584 YES and 95,720 NO;
- 360,448 exact vertex-pinning witness-set comparisons;
- 131,072 exact assignment-pinning witness-set comparisons;
- nine additional targeted regression invocations;
- unchanged query width, graph, formulas and seed;
- containment in original candidate and assignment masks;
- the query bound and validity of returned witnesses for the original instance.

The targeted regressions include some instances already present in the
exhaustive domains; the counts above do not claim 98,313 distinct inputs.

The hybrid verifier enumerates the four positive cliques and seven nontrivial
bipartite negatives at `n=4,k=3`, checks the robust DAG conditions, rejects an
invalid certificate, and verifies the substituted ordinary circuit on all 64
graphs. The distribution verifier checks exact finite counting and the oracle
extension used by the source-transfer proof.

The finite domains are specified in the scripts. Their enumeration and the
truth-table formula encoding are deliberately exponential. They validate
reference implementations and counterexamples, not an efficient NP solver or
a proof of asymptotic circuit lower bounds.

## Remaining mathematical task

The central missing implication is still:

```text
small unrestricted circuit for the hard projection
  => small representation satisfying an applicable lower bound's hypotheses.
```

For the general CLO route, this requires an actual monotone outer DAG, robust
correctness for every admissible oracle interpretation, polynomial total size,
and the required locality and positive-side overlap bounds. A polynomial cover
of exceptional pairs supplies only part of those data.

For anchor plus polynomial-cardinality positive cleanup, the new substitution
theorem removes every oracle. A successful representation theorem in that
restricted template would already prove ordinary monotone compression; merely
finding low-locality anchor rectangles does not establish it.

The source theorem is Krajicek--Oliveira,
[Theorem 2](https://arxiv.org/html/1704.06241v3), which yields
`n^{Omega(sqrt(k)/d)}` under its stated locality and `A_d` hypotheses. The new
distribution note checks the measure conversion; it does not create the missing
representation. The canonical ledger keeps T7ac and T10 open.
