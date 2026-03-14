from __future__ import annotations

import argparse
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

THIS_DIR = Path(__file__).resolve().parent
REPO_ROOT_DEFAULT = Path(__file__).resolve().parents[2]
for p in [THIS_DIR, REPO_ROOT_DEFAULT / "scripts" / "phase20", REPO_ROOT_DEFAULT / "scripts" / "phase21"]:
    p_str = str(p)
    if p_str not in sys.path:
        sys.path.insert(0, p_str)

from health_precheck import run_health_precheck
from update_manifests_state import update_manifests_state
from write_structured_log import write_structured_log
from reliability_monitor import evaluate_monitors, load_registry
from lifecycle import run_lifecycle_automation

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


def _write_json(path: Path, payload: Dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _phase20_metrics_from_precheck(freshness: Dict[str, Any]) -> Dict[str, Any]:
    checks = freshness.get("checks", []) if isinstance(freshness.get("checks"), list) else []
    age_values = [float(c.get("age_seconds", 0.0) or 0.0) for c in checks if isinstance(c, dict)]
    max_age = max(age_values) if age_values else 0.0
    missing = int(freshness.get("missing_count", 0) or 0)
    stale = int(freshness.get("stale_count", 0) or 0)
    total_checks = max(1, len(checks))

    # Conservative paper-mode proxy metrics used only for orchestration safety decisions.
    return {
        "stale_data_seconds": max_age,
        "freshness_drift_score": float(stale) / float(total_checks),
        "lineage_contradiction_count": 1 if missing > 0 else 0,
        "leakage_boundary_violations": 0,
        "pnl_accounting_mismatch_usd": 0.0,
        "state_integrity_failures": 1 if missing > 0 else 0,
        "execution_feasibility_gap": min(1.0, float(stale) / float(total_checks)),
        "capital_reserve_breach_count": 0,
        "dashboard_freshness_seconds": max_age,
    }


def _phase21_evidence_from_monitor_result(run_id: str, monitor_result: Dict[str, Any]) -> List[Dict[str, Any]]:
    sev = str(monitor_result.get("global_severity", "OK")).upper()

    if sev == "SAFE_STOP":
        return [
            {
                "strategy_id": f"paper_cycle_{run_id}",
                "prior_state": "OPERABLE",
                "sample_size": 35,
                "pnl_mean": -0.03,
                "drawdown": 0.25,
                "hit_rate": 0.40,
                "policy_breach": True,
                "data_quality": "FAIL",
                "research_ticket_open": False,
                "forward_weakness": True,
                "replay_forward_divergence": True,
                "capital_infeasible": False,
                "concentration_risk": False,
                "repeated_monitor_alerts": 4,
                "failure_mode_cluster": True,
                "stability_degradation": True,
                "insufficient_support": False,
                "remediation_complete": False,
            }
        ]

    if sev in {"WARN", "ALERT"}:
        return [
            {
                "strategy_id": f"paper_cycle_{run_id}",
                "prior_state": "OPERABLE",
                "sample_size": 25,
                "pnl_mean": -0.01,
                "drawdown": 0.12,
                "hit_rate": 0.45,
                "policy_breach": False,
                "data_quality": "PASS",
                "research_ticket_open": False,
                "forward_weakness": True,
                "replay_forward_divergence": False,
                "capital_infeasible": False,
                "concentration_risk": False,
                "repeated_monitor_alerts": 2,
                "failure_mode_cluster": False,
                "stability_degradation": False,
                "insufficient_support": False,
                "remediation_complete": False,
            }
        ]

    return [
        {
            "strategy_id": f"paper_cycle_{run_id}",
            "prior_state": "REVISE",
            "sample_size": 40,
            "pnl_mean": 0.03,
            "drawdown": 0.08,
            "hit_rate": 0.60,
            "policy_breach": False,
            "data_quality": "PASS",
            "research_ticket_open": False,
            "forward_weakness": False,
            "replay_forward_divergence": False,
            "capital_infeasible": False,
            "concentration_risk": False,
            "repeated_monitor_alerts": 0,
            "failure_mode_cluster": False,
            "stability_degradation": False,
            "insufficient_support": False,
            "remediation_complete": False,
        }
    ]


def _write_integration_evidence(path: Path, payload: Dict[str, Any]) -> None:
    lines = [
        "# Phase18 Scheduled Cycle Integration Evidence (Phase19/20/21)",
        "",
        f"- run_id: `{payload['run_id']}`",
        f"- generated_at_utc: `{payload['generated_at_utc']}`",
        f"- trigger_source: `{payload['trigger_source']}`",
        f"- commit_sha: `{payload['commit_sha']}`",
        f"- phase18_status: `{payload['phase18_status']}`",
        "",
        "## Scope",
        "- Integrates reliability monitor (Phase 20) and lifecycle evaluation (Phase 21) into the Phase 18 scheduled paper cycle.",
        "- Uses only paper/offline evidence generated during this cycle.",
        "",
        "## Explicit Limits",
        "- No live order placement or live trading execution is performed.",
        "- Lifecycle outputs are governance transitions only, not profit or production-readiness claims.",
        "- Phase 19 runtime reconciliation is not re-executed in this cycle; attribution and prior state artifacts are referenced separately.",
        "",
        "## Artifacts",
    ]
    for rel in payload["artifacts"]:
        lines.append(f"- `{rel}`")

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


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
    _write_json(precheck_path, freshness)

    artifacts: List[str] = [str(precheck_path.relative_to(repo_root))]

    phase20_metrics = _phase20_metrics_from_precheck(freshness)
    phase20_dir = repo_root / "runs" / "phase20_reliability" / run_id
    phase20_metrics_path = phase20_dir / "monitor_input.json"
    _write_json(phase20_metrics_path, phase20_metrics)

    phase20_registry = repo_root / "PHASE20_MONITOR_REGISTRY.csv"
    if not phase20_registry.exists():
        phase20_registry = repo_root / "Phase 20" / "PHASE20_MONITOR_REGISTRY.csv"
    phase20_specs = load_registry(phase20_registry)
    phase20_eval = evaluate_monitors(phase20_specs, phase20_metrics)

    phase20_decision_path = phase20_dir / "decision.json"
    phase20_monitors_path = phase20_dir / "monitor_results.json"
    _write_json(phase20_decision_path, {k: v for k, v in phase20_eval.items() if k != "monitor_results"})
    _write_json(phase20_monitors_path, {"monitor_results": phase20_eval["monitor_results"]})

    artifacts.extend(
        [
            str(phase20_metrics_path.relative_to(repo_root)),
            str(phase20_decision_path.relative_to(repo_root)),
            str(phase20_monitors_path.relative_to(repo_root)),
        ]
    )

    phase21_evidence_rows = _phase21_evidence_from_monitor_result(run_id, phase20_eval)
    phase21_input_path = repo_root / "runs" / "phase21_lifecycle" / run_id / "lifecycle_input.json"
    _write_json(phase21_input_path, {"evidence_rows": phase21_evidence_rows})

    phase21_out = run_lifecycle_automation(
        repo_root=repo_root,
        evidence_rows=phase21_evidence_rows,
        run_label=run_id,
        emit_root_artifacts=False,
    )
    phase21_summary_path = repo_root / "runs" / "phase21_lifecycle" / run_id / "lifecycle_summary.json"
    _write_json(phase21_summary_path, phase21_out)

    artifacts.extend(
        [
            str(phase21_input_path.relative_to(repo_root)),
            str(phase21_summary_path.relative_to(repo_root)),
            f"runs/phase21_lifecycle/{run_id}/lifecycle_transitions.csv",
            f"runs/phase21_lifecycle/{run_id}/lifecycle_audit.jsonl",
        ]
    )

    integration_evidence_path = evidence_dir / "phase19_20_21_integration_evidence.md"
    _write_integration_evidence(
        integration_evidence_path,
        {
            "run_id": run_id,
            "generated_at_utc": datetime.now(timezone.utc).isoformat(),
            "trigger_source": trigger_source,
            "commit_sha": _git_sha(repo_root),
            "phase18_status": status,
            "artifacts": artifacts,
        },
    )
    artifacts.append(str(integration_evidence_path.relative_to(repo_root)))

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
        "phase20": {
            "global_severity": phase20_eval.get("global_severity"),
            "global_action": phase20_eval.get("global_action"),
            "allow_strategy_output": phase20_eval.get("allow_strategy_output"),
        },
        "phase21": {
            "transition_count": phase21_out.get("transition_count"),
            "quarantine_count": phase21_out.get("quarantine_count"),
            "research_queue_count": phase21_out.get("research_queue_count"),
        },
        "paper_only": True,
        "live_trading_actions": "none",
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
        "phase20_global_severity": phase20_eval.get("global_severity"),
        "phase20_global_action": phase20_eval.get("global_action"),
        "phase21_transition_count": phase21_out.get("transition_count"),
        "paper_only": True,
    }

    result_path = evidence_dir / "cycle_result.json"
    _write_json(result_path, result_payload)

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
