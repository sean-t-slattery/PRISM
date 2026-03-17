from __future__ import annotations

import argparse
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

from health_precheck import run_health_precheck
from update_manifests_state import update_manifests_state
from write_structured_log import write_structured_log

DEFAULT_REQUIRED_PATHS = [
    "README.md",
    "PAPER_RUN_MANIFEST.json",
    "scripts/run_audit_layer.py",
]


def _utc_stamp() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def _git_sha(repo_root: Path) -> str:
    try:
        out = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=str(repo_root), text=True)
        return out.strip()
    except Exception:
        return "unknown"


def run_cycle(args: argparse.Namespace) -> int:
    repo_root = Path(args.repo_root).resolve()
    run_id = args.run_id or f"phase18-{_utc_stamp()}"
    trigger_source = args.trigger_source
    required_paths = args.required_path if args.required_path else list(DEFAULT_REQUIRED_PATHS)

    freshness = run_health_precheck(
        repo_root=repo_root,
        required_paths=required_paths,
        freshness_sla_seconds=float(args.freshness_sla_seconds),
    )

    status = "success" if freshness.get("overall_ok", False) else "failure"
    failure_reason = "" if status == "success" else "health_precheck_failed"

    evidence_dir = repo_root / "runs" / "phase18" / "evidence" / run_id
    evidence_dir.mkdir(parents=True, exist_ok=True)

    precheck_path = evidence_dir / "health_precheck.json"
    with precheck_path.open("w", encoding="utf-8") as f:
        json.dump(freshness, f, indent=2, sort_keys=True)

    artifacts: List[str] = [str(precheck_path.relative_to(repo_root))]

    update_out = update_manifests_state(
        repo_root=repo_root,
        run_id=run_id,
        trigger_source=trigger_source,
        commit_sha=_git_sha(repo_root),
        status=status,
        failure_reason=failure_reason,
        artifacts=artifacts,
        freshness_summary={
            "overall_ok": freshness.get("overall_ok", False),
            "missing_count": freshness.get("missing_count", 0),
            "stale_count": freshness.get("stale_count", 0),
        },
    )

    log_record: Dict[str, Any] = {
        "run_id": run_id,
        "phase": "phase18_automation_cycle",
        "trigger_source": trigger_source,
        "status": status,
        "failure_reason": failure_reason,
        "repo_root": str(repo_root),
        "required_paths": required_paths,
        "freshness_summary": {
            "overall_ok": freshness.get("overall_ok", False),
            "missing_count": freshness.get("missing_count", 0),
            "stale_count": freshness.get("stale_count", 0),
        },
        "artifacts": artifacts,
        "state_path": update_out["state_path"],
        "manifest_path": update_out["manifest_path"],
    }

    log_out = write_structured_log(repo_root / "runs" / "phase18" / "cron_execution.log.jsonl", log_record)

    result_payload = {
        "run_id": run_id,
        "status": status,
        "failure_reason": failure_reason,
        "trigger_source": trigger_source,
        "artifacts": artifacts,
        "state_path": update_out["state_path"],
        "manifest_path": update_out["manifest_path"],
        "log_checksum_marker": log_out.get("checksum_marker"),
        "required_paths": required_paths,
    }

    result_path = evidence_dir / "cycle_result.json"
    with result_path.open("w", encoding="utf-8") as f:
        json.dump(result_payload, f, indent=2, sort_keys=True)

    print(json.dumps(result_payload, indent=2, sort_keys=True))
    return 0 if status == "success" else 2


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Run Phase 18 scheduled automation cycle entrypoint")
    p.add_argument("--repo-root", default=".")
    p.add_argument("--run-id", default="")
    p.add_argument("--trigger-source", default="manual_test", help="scheduled|manual_test|replay")
    p.add_argument("--freshness-sla-seconds", default=86400.0, type=float)
    p.add_argument(
        "--required-path",
        action="append",
        help="Path relative to repo root; repeatable. If omitted, defaults are used.",
    )
    return p


if __name__ == "__main__":
    parser = build_parser()
    ns = parser.parse_args()
    sys.exit(run_cycle(ns))
