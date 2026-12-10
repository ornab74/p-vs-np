# Finite proof-audit verification evidence

The configured full source verifier runner now contains **51 suites**.
The historical [latest-results.json](latest-results.json) records the old
36-suite local execution, not the current manifest. An additional
[32-suite checkpoint](checkpoints/18ccca371c4c73e9c147c0c8031879ca0236c422.json)
preserves its own original script hashes and outcomes.

The previous full CI run on `4a02f7a` completed at **45/47** because two verifier files were missing. Both scripts and both associated standalone reports have been restored byte-for-byte from commit `0581aaf`. The latest full run is tracked separately in GitHub Actions.

The 48-suite run on `93d1f1c` [completed successfully](https://github.com/ornab74/p-vs-np/actions/runs/48388805300), including the restored files. The expanded 49-suite run is tracked separately.

The [49-suite run on `3463c97`](https://github.com/ornab74/p-vs-np/actions/runs/48392773631) completed successfully. The expanded 50-suite run is tracked separately.

The [50-suite run on `86c17fc`](https://github.com/ornab74/p-vs-np/actions/runs/48489457174) completed successfully. The expanded 51-suite run is tracked separately.

The latest **standalone local** reports are:
- [Whole clique/coloring closure and finite semantic audit barrier](clique-closure-audit-local.json)
- [Uniform guarded approximation and adaptive fixing](uniform-guard-approximation-local.json)
- [Oracle frontiers, mixed-gate certificates and joint profile compatibility](oracle-frontier-profile-barrier-local.json)
- [Negative rejection saturation and negative-overlap bounds](negative-rejection-saturation-local.json)
- [Negative-profile sampling and sharp graph-input floor](negative-profiles-and-edge-floor-local.json)
- [Bidirectional accepting/rejecting oracle certificates](bidirectional-oracle-local.json)
- [Unread graph-input locality floor and its sharpness construction](graph-input-locality-local.json)
- [Earlier positive support sparsification](oracle-support-tail-local.json)
- [Source scan Bob-depth audit](source-bob-depth-local.json)
- [KW natural consistency tradeoff](kw-consistency-local.json)
- [Off-promise SAT reduction](off-promise-reduction-local.json)

Other preserved standalone records cover [KW reachability](kw-reachability-local.json),
[zero-defect scan](zero-defect-scan-local.json), and
[matching-prefix reachability](matching-prefix-local.json).
These reports are **not** represented as the current full runner execution.
GitHub Actions on the published commit separately compiles all Python tools
and runs the exact full manifest.

Reproduce from the repository root:

```bash
python -m compileall -q tools
python tools/run_verifiers.py --report verification/reproduced-results.json
```

Finite checks provide regression evidence for the named constructions, not
asymptotic theorems or a P-versus-NP proof. Source code is the authoritative
version of each check; published Git blob hashes and SHA-256 in each
standalone record identify the executed bytes. The source notes identify
the domains, circuit classes and parameter regimes to which a theorem applies.
