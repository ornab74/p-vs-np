# Finite verification evidence

[`latest-results.json`](latest-results.json) records the completed local run
of the preceding 36-suite manifest in `tools/run_verifiers.py`. It contains each
executed script's path and SHA-256, exit status, captured output, elapsed time,
the runner's SHA-256, Python version, completion time, and aggregate outcome.

The retained
[`18ccca371c4c73e9c147c0c8031879ca0236c422` checkpoint](checkpoints/18ccca371c4c73e9c147c0c8031879ca0236c422.json)
records the earlier 32-suite run. Before preserving it, the runner and all
32 executed scripts were checked against that report's hashes. Those bytes
are also checked against the named repository checkpoint during publication.
This historical report describes that checkpoint, not the later enlarged
manifest.

The current manifest contains 44 suites. The latest independent standalone source verifier is [accepting-support sparsification and tail checks](oracle-support-tail-local.json); the previous local source Bob-depth check is [preserved](source-bob-depth-local.json) for its exact combinatorial identities, while its earlier stronger source exponent was corrected in the linked proof note. The newest standalone local run is [source Bob-depth audit](source-bob-depth-local.json), tested against the corresponding exact Git blob; the two earlier standalone local runs remain [KW consistency](kw-consistency-local.json) and [off-promise reduction](off-promise-reduction-local.json). the two new standalone local runs are [KW consistency](kw-consistency-local.json) and [off-promise reduction](off-promise-reduction-local.json). The preceding 40-suite run is retained as GitHub CI evidence; the new standalone local checker is recorded in [kw-transcript-unfolding-local.json](kw-transcript-unfolding-local.json). The previous source CI run verified 39 suites, and the new run verifies the expanded manifest. The latest standalone local run is recorded in [matching-prefix-local.json](matching-prefix-local.json). Standalone local runs of the two added suites are recorded in [kw-reachability-local.json](kw-reachability-local.json) and [zero-defect-scan-local.json](zero-defect-scan-local.json). The preceding full local report remains unchanged; the new GitHub Actions run is separate evidence for the full updated manifest.

To reproduce the current run from the repository root:

```bash
python -m compileall -q tools
python tools/run_verifiers.py --report verification/latest-results.json
```

The verifiers use the standard library and Python 3.10 or later. The repository
GitHub Actions workflow uses Python 3.12, compiles all tools, and runs the same
manifest. Its run for the publication commit provides a separate remote
execution; the committed report is the recorded local execution. Timestamps
and runtimes will vary between runs.

Each hash identifies the source bytes that were executed. The committed report
does not include its own commit hash, since embedding that hash would create a
circular dependency between the commit and its contents. The publication PR
links the actual commit and the workflow run for that exact commit.

These are finite regression and reference-construction checks. A `36/36`
result means every configured verifier returned successfully. It is not a
research ranking, an asymptotic theorem proved by testing, or a P-vs-NP
completion score. General statements depend on the written proofs and their
explicit hypotheses in the research notes and theorem ledger.
