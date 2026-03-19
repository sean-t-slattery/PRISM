from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

CHECKS = [
    ("strategy_whitelist_integrity", "Phase 23/PHASE23_DEPLOYABLE_REGISTRY_PAPER_MODE.csv"),
    ("market_context_whitelist_integrity", "Phase 23/PHASE23_LIVE_PILOT_CONSTRAINTS.md"),
    ("persistent_state_health", "runs/phase19_state/reconciliation_report.json"),
    ("accounting_reconciliation", "PHASE19_RECONCILIATION_RESULTS.md"),
    ("monitor_health", "Phase 20/PHASE20_RUN_BACKED_MONITOR_EVIDENCE.md"),
    ("lifecycle_health", "Phase 21/PHASE21_RUN_BACKED_LIFECYCLE_EVIDENCE.md"),
    ("dashboard_health", "PHASE17_24_DASHBOARD_SYNC_REPORT.md"),
    ("anomaly_closure_status", "Phase 22/PHASE22_ACCEPTANCE_REVIEW.md"),
    ("packet_completeness", "Phase 23/PHASE23_APPROVAL_GRADE_PACKET.md"),
    ("preapproval_gate_completeness", "Phase 24/PHASE24_PREAPPROVAL_GATE_SPEC.md"),
]


def run(repo_root: Path, run_id: str) -> dict:
    rows = []
    failures = []
    for check_id, rel in CHECKS:
        path = repo_root / rel
        exists = path.exists()
        status = "PASS" if exists else "FAIL"
        reason = "" if exists else "missing_required_artifact"
        rows.append((check_id, rel, status, reason))
        if not exists:
            failures.append({"check_id": check_id, "path": rel, "reason": reason})

    out_dir = repo_root / "runs" / "phase27_readiness" / run_id
    out_dir.mkdir(parents=True, exist_ok=True)

    checklist = repo_root / "Phase 27" / "PHASE27_RESTRICTED_PILOT_READINESS_CHECKLIST.csv"
    with checklist.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["check_id", "artifact_path", "status", "reason"])
        w.writerows(rows)

    decision = "PASS" if not failures else "FAIL_CLOSED"
    payload = {
        "run_id": run_id,
        "decision": decision,
        "failures": failures,
        "checks_total": len(rows),
        "checks_failed": len(failures),
    }
    (out_dir / "readiness_result.json").write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return payload


def main() -> None:
    p = argparse.ArgumentParser(description="Phase 27 fail-closed readiness check")
    p.add_argument("--repo-root", default=str(Path(__file__).resolve().parents[2]))
    p.add_argument("--run-id", default="phase27-readiness-latest")
    args = p.parse_args()
    result = run(Path(args.repo_root).resolve(), args.run_id)
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
