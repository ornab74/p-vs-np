#!/usr/bin/env python3
"""Run the finite proof-audit regressions and optionally write their evidence.

These checks exercise finite models and counterexamples. A passing suite is
not a proof of an asymptotic complexity separation.
"""

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time


VERIFIERS = (
    "minimal_orientation.py",
    "orientation_vertex_support.py",
    "kw_orientation_defect.py",
    "orientation_mass_spike.py",
    "certificate_margin_check.py",
    "certificate_clo_locality.py",
    "witness_template_locality.py",
    "anchor_design_check.py",
    "verify_layered_pinning.py",
    "verify_distribution_transfer.py",
    "verify_hybrid_clo_protocol.py",
    "verify_robust_clo.py",
    "verify_guard_clo.py",
    "verify_rainbow_rectangle.py",
    "verify_guard_cover.py",
    "verify_rectangle_vertex_cover.py",
    "verify_oracle_fixing.py",
    "verify_oracle_closure.py",
    "verify_oracle_cleanup.py",
    "verify_clique_repair_rigidity.py",
    "verify_shared_threshold_repair.py",
    "verify_negative_cleanup_hardness.py",
    "verify_fixing_optimization_complexity.py",
    "verify_distributional_monotone_bound.py",
    "verify_tagged_small_base.py",
    "verify_one_sided_symmetry.py",
    "verify_orbitwise_symmetry.py",
    "verify_positive_profile_normal_form.py",
    "verify_positive_profile_mass.py",
    "verify_oracle_certificate_load.py",
    "verify_constant_fixing_cover.py",
    "counterexample_amplification_bound.py",
    "counterexample_force_and_masked_gate.py",
    "counterexample_graph_blind_audits.py",
    "counterexample_localnot_restriction.py",
    "kw_defect_programming_barrier.py",
    "verify_kw_reachability.py",
    "verify_zero_defect_scan.py",
    "verify_matching_prefix_reach.py",
    "verify_kw_transcript_unfolding.py",
    "verify_kw_consistency_tradeoff.py",
    "verify_off_promise_reduction.py",
    "verify_source_bob_depth.py",
    "verify_oracle_support_tail.py",
    "verify_bidirectional_oracle.py",
    "verify_graph_input_locality.py",
    "verify_negative_profiles_and_edge_floor.py",
    "verify_negative_rejection_saturation.py",
    "verify_oracle_frontier_and_profile_barrier.py",
    "verify_uniform_guard_approximation.py",
    "verify_clique_closure_audit.py",
    "verify_maximal_gap_family.py",
    "verify_frozen_invariants.py",
    "verify_hazard_restrictions.py",
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path, help="Optional JSON evidence file")
    args = parser.parse_args()
    tools_dir = Path(__file__).resolve().parent
    results = []

    for name in VERIFIERS:
        path = tools_dir / name
        started = time.monotonic()
        record = {"file": f"tools/{name}", "status": "failed"}
        try:
            record["sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
            # -E ignores PYTHONOPTIMIZE so the subprocess keeps assertions on.
            process = subprocess.run(
                [sys.executable, "-E", str(path)],
                cwd=tools_dir.parent,
                capture_output=True,
                text=True,
                timeout=120,
                check=False,
            )
            record.update(
                exit_code=process.returncode,
                stdout=process.stdout,
                stderr=process.stderr,
                status="passed" if process.returncode == 0 else "failed",
            )
        except (OSError, subprocess.TimeoutExpired) as error:
            record["error"] = str(error)
        record["seconds"] = round(time.monotonic() - started, 3)
        results.append(record)
        print(f"{record['status'].upper()}: {name} ({record['seconds']:.3f}s)", flush=True)
        for stream in ("stdout", "stderr", "error"):
            if record.get(stream):
                print(str(record[stream]).rstrip(), flush=True)

    passed = sum(record["status"] == "passed" for record in results)
    report = {
        "schema_version": 1,
        "completed_at_utc": datetime.now(timezone.utc).isoformat(),
        "python": sys.version,
        "runner_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "scope": "Finite regression checks; no asymptotic or P-vs-NP proof claim.",
        "passed": passed,
        "total": len(results),
        "all_passed": passed == len(results),
        "checks": results,
    }
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Finite verifier suites: {passed}/{len(results)} passed.", flush=True)
    print(report["scope"], flush=True)
    return 0 if report["all_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
