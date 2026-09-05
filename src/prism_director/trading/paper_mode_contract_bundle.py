from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
from typing import Any, Dict, Mapping, Sequence

from src.prism_director.trading.artifact_requirements import (
    canonical_json,
    deterministic_artifact_id,
    deterministic_manifest_id,
    evaluate_artifact_requirements,
    load_artifact_requirement_contract,
)
from src.prism_director.trading.execution_gating import evaluate_execution_gate
from src.prism_director.trading.monitoring_invariants import evaluate_monitoring_invariants
from src.prism_director.trading.risk_throttles import evaluate_risk_throttles
from src.prism_director.trading.signal_eligibility import evaluate_signal_eligibility
from src.prism_director.trading.theorem_assumption_mapping import verify_theorem_assumption_mapping


DEFAULT_BUNDLE_CONTRACT_PATH = (
    Path(__file__).resolve().parents[3]
    / "docs/project-plan/contracts/paper_mode_contract_bundle.json"
)
CREDENTIAL_ENVIRONMENT_VARIABLES = (
    "KALSHI_PRIVATE_KEY_PATH",
    "KALSHI_KEY_ID",
    "KALSHI_KEY_SECRET",
    "KALSHI_BEARER_TOKEN",
)


def load_paper_mode_contract_bundle(
    path: str | Path = DEFAULT_BUNDLE_CONTRACT_PATH,
) -> Dict[str, Any]:
    """Load the credential-free B8 bundle contract."""
    return json.loads(Path(path).read_text(encoding="utf-8"))


def credential_environment_present(
    environ: Mapping[str, str] | None = None,
) -> list[str]:
    """Return non-empty venue credential variables without reading their values."""
    environment = os.environ if environ is None else environ
    return [name for name in CREDENTIAL_ENVIRONMENT_VARIABLES if environment.get(name)]


def _artifact(run_id: str, artifact_type: str, payload: dict, depends_on: list[str]) -> dict:
    return {
        "artifact_id": deterministic_artifact_id(run_id, artifact_type, payload),
        "artifact_type": artifact_type,
        "payload": payload,
        "content_sha256": hashlib.sha256(canonical_json(payload).encode("utf-8")).hexdigest(),
        "depends_on": depends_on,
    }


def build_paper_mode_bundle_fixture(now_epoch_s: float) -> Dict[str, Any]:
    """Build a deterministic in-memory fixture for the non-executing B8 check."""
    run_id = "paper-contract-bundle-fixture-001"
    posterior_output_id = "posterior-bundle-fixture-001"
    decision_output_id = "decision-bundle-fixture-001"

    posterior = _artifact(
        run_id,
        "posterior",
        {
            "posterior_artifact_id": posterior_output_id,
            "source_hash": "a" * 64,
        },
        [],
    )
    decision = _artifact(
        run_id,
        "decision",
        {
            "decision_artifact_id": decision_output_id,
            "posterior_artifact_id": posterior_output_id,
            "decision": "TRADE",
        },
        [posterior["artifact_id"]],
    )
    paper_execution = _artifact(
        run_id,
        "paper_execution",
        {
            "decision_artifact_id": decision_output_id,
            "execution_mode": "paper",
            "order_placement_requested": False,
        },
        [decision["artifact_id"]],
    )
    artifacts = [posterior, decision, paper_execution]

    return {
        "signal_artifact": {
            "run_id": run_id,
            "market_id": "PAPER-MKT-BUNDLE",
            "posterior_artifact_id": posterior_output_id,
            "posterior_schema_version": "posterior-state-v1",
            "generated_at_epoch_s": now_epoch_s - 60.0,
            "posterior": {"mean_yes": 0.57, "var": 0.02, "confidence": 0.84},
            "provenance": {
                "evidence_hash": "sha256:bundle-fixture",
                "source_run_id": run_id,
                "feature_schema_version": "features-v1",
            },
            "calibration": {"calibration_score": 0.91},
            "diagnostics": {"contradiction_score": 0.05},
            "theorem_assumptions": {
                "bounded_probability_space": True,
                "positive_posterior_mass": True,
                "finite_variance": True,
                "evidence_exchangeability_scope_documented": True,
            },
        },
        "execution_request": {
            "run_id": run_id,
            "market_id": "PAPER-MKT-BUNDLE",
            "decision": "TRADE",
            "decision_artifact_id": decision_output_id,
            "execution_mode": "paper",
            "paper_execution_enabled": True,
            "approval": {
                "approval_id": "paper-approval-bundle-fixture-001",
                "scope": "paper_execution_only",
                "expires_at_epoch_s": now_epoch_s + 3600.0,
            },
            "live_write_requested": False,
            "order_placement_requested": False,
        },
        "risk_candidate": {
            "run_id": run_id,
            "market_id": "PAPER-MKT-BUNDLE",
            "proposed_notional": 40.0,
            "proposed_size": 4.0,
            "existing_total_notional": 120.0,
            "existing_market_notional": 20.0,
            "open_market_count": 2,
            "account_equity": 1000.0,
            "current_drawdown_pct": 0.01,
            "error_rate": 0.0,
            "data_generated_at_epoch_s": now_epoch_s - 60.0,
            "posterior_confidence": 0.72,
            "safe_stop": {
                "active": False,
                "requires_manual_reset": False,
                "manual_reset_completed": False,
            },
        },
        "monitoring_snapshot": {
            "run_id": run_id,
            "monitor_snapshot_id": "monitor-bundle-fixture-001",
            "heartbeat": {"last_seen_epoch_s": now_epoch_s - 30.0},
            "reconciliation": {"status": "PASS", "mismatch_count": 0},
            "feed": {"last_update_epoch_s": now_epoch_s - 45.0, "contradiction_score": 0.01},
            "runtime": {"status": "OK"},
            "alerts": {"error_rate": 0.0, "open_alert_count": 0},
            "safe_stop": {
                "active": False,
                "requires_manual_reset": False,
                "manual_reset_completed": False,
            },
        },
        "artifact_manifest": {
            "run_id": run_id,
            "manifest_id": deterministic_manifest_id(run_id, artifacts),
            "mode": "paper_mode_only",
            "non_authorizing": True,
            "live_write_requested": False,
            "order_placement_requested": False,
            "artifacts": artifacts,
            "retention": {
                "immutable": True,
                "overwrite_policy": "append_or_new_artifact_id",
                "retention_class": "permanent_research_lineage",
            },
            "current_truth_update": {
                "required": True,
                "status_board_path": "docs/project-plan/STATUS_BOARD.md",
                "verification_matrix_path": "docs/project-plan/VERIFICATION_MATRIX.md",
            },
            "stale_claim_demotion": {
                "required": True,
                "stale_claims_reviewed": True,
                "historical_supersession_path": "docs/project-plan/HISTORICAL_PACKET_SUPERSESSION_2026-04-28.md",
            },
        },
    }


def _cross_contract_lineage_passes(fixture: Mapping[str, Any]) -> bool:
    """Check only in-memory fixture linkage; this function does not execute trades."""
    manifest = fixture["artifact_manifest"]
    artifacts = manifest["artifacts"]
    signal = fixture["signal_artifact"]
    execution = fixture["execution_request"]
    return (
        signal["run_id"] == manifest["run_id"] == execution["run_id"]
        and signal["posterior_artifact_id"] == artifacts[0]["payload"]["posterior_artifact_id"]
        and execution["decision_artifact_id"] == artifacts[1]["payload"]["decision_artifact_id"]
        and execution["decision_artifact_id"] == artifacts[2]["payload"]["decision_artifact_id"]
    )


def run_paper_mode_contract_bundle(
    *,
    now_epoch_s: float = 1_800_000_000.0,
    environ: Mapping[str, str] | None = None,
    contract: Mapping[str, Any] | None = None,
) -> Dict[str, Any]:
    """Run every B1-B7 paper contract on a deterministic credential-free fixture.

    A passing result is only evidence that the static paper-mode controls agree.
    It does not create execution instructions, use venue access, or promote any
    alpha, readiness, or trading claim.
    """
    c = dict(contract or load_paper_mode_contract_bundle())
    credential_variables_present = credential_environment_present(environ)
    failures: list[str] = []

    if c.get("mode") != "paper_mode_only":
        failures.append("contract_not_paper_mode_only")
    if c.get("non_authorizing") is not True:
        failures.append("contract_not_non_authorizing")
    if credential_variables_present:
        failures.append("credential_environment_present")

    fixture = build_paper_mode_bundle_fixture(now_epoch_s)
    checks = {
        "signal_eligibility": evaluate_signal_eligibility(
            fixture["signal_artifact"], now_epoch_s=now_epoch_s
        ),
        "theorem_assumption_mapping": verify_theorem_assumption_mapping(),
        "execution_gating": evaluate_execution_gate(
            fixture["execution_request"], now_epoch_s=now_epoch_s
        ),
        "risk_throttles": evaluate_risk_throttles(
            fixture["risk_candidate"], now_epoch_s=now_epoch_s
        ),
        "monitoring_invariants": evaluate_monitoring_invariants(
            fixture["monitoring_snapshot"], now_epoch_s=now_epoch_s
        ),
        "artifact_requirements": evaluate_artifact_requirements(
            fixture["artifact_manifest"]
        ),
    }
    expected_statuses = {
        "signal_eligibility": "ELIGIBLE",
        "theorem_assumption_mapping": "PASS",
        "execution_gating": "PAPER_EXECUTION_ALLOWED",
        "risk_throttles": "THROTTLE_PASS",
        "monitoring_invariants": "OK",
        "artifact_requirements": "VALID",
    }
    for name, expected_status in expected_statuses.items():
        if checks[name].get("status") != expected_status:
            failures.append(f"check_failed:{name}")
        if checks[name].get("non_authorizing") is not True:
            failures.append(f"check_authorization_boundary_failed:{name}")

    if not _cross_contract_lineage_passes(fixture):
        failures.append("cross_contract_lineage_mismatch")

    return {
        "schema_version": "prism-paper-mode-contract-bundle-result-v1",
        "bundle_contract_schema_version": c.get("schema_version"),
        "mode": "paper_mode_only",
        "status": "PASS" if not failures else "BLOCKED",
        "bundle_passed": not failures,
        "credential_variables_present": credential_variables_present,
        "checks": checks,
        "cross_contract_lineage_valid": "cross_contract_lineage_mismatch" not in failures,
        "fail_reasons": sorted(set(failures)),
        "non_authorizing": True,
    }
