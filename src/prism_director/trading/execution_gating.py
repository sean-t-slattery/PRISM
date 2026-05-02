from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, Mapping, Optional

DEFAULT_EXECUTION_GATING_CONTRACT_PATH = (
    Path(__file__).resolve().parents[3] / "docs/project-plan/contracts/execution_gating_contract.json"
)


def load_execution_gating_contract(path: str | Path = DEFAULT_EXECUTION_GATING_CONTRACT_PATH) -> Dict[str, Any]:
    """Load the paper-mode execution-gating contract artifact."""
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _is_non_empty_string(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _require_path(payload: Mapping[str, Any], dotted_path: str, failures: list[str]) -> Optional[Any]:
    cur: Any = payload
    for part in dotted_path.split("."):
        if not isinstance(cur, Mapping) or part not in cur:
            failures.append(f"missing_required_field:{dotted_path}")
            return None
        cur = cur[part]
    return cur


def evaluate_execution_gate(
    request: Mapping[str, Any],
    *,
    contract: Optional[Mapping[str, Any]] = None,
    now_epoch_s: Optional[float] = None,
) -> Dict[str, Any]:
    """Evaluate a paper-mode execution request without placing orders.

    This B3 gate is deliberately non-authorizing. It checks default-off,
    paper-only approval, decision-artifact linkage, and live/write-request
    rejection. It never imports or calls any exchange client.
    """

    c = dict(contract or load_execution_gating_contract())
    failures: list[str] = []
    checked_fields: list[str] = []

    if c.get("mode") != "paper_mode_only":
        failures.append("contract_not_paper_mode_only")
    if c.get("non_authorizing") is not True:
        failures.append("contract_not_non_authorizing")

    for path in ["run_id", "market_id"]:
        value = _require_path(request, path, failures)
        checked_fields.append(path)
        if value is not None and not _is_non_empty_string(value):
            failures.append(f"invalid_required_field:{path}")

    decision = _require_path(request, "decision", failures)
    checked_fields.append("decision")
    if decision not in {"TRADE", "NO_TRADE"}:
        failures.append("invalid_decision")

    for path in ["live_write_requested", "order_placement_requested"]:
        value = _require_path(request, path, failures)
        checked_fields.append(path)
        if value is not False:
            failures.append(path)

    execution_mode = _require_path(request, "execution_mode", failures)
    checked_fields.append("execution_mode")
    if execution_mode != c.get("allowed_execution_mode", "paper"):
        failures.append("non_paper_execution_mode")

    if decision == "NO_TRADE":
        return {
            "schema_version": "prism-execution-gate-evaluation-v1",
            "contract_schema_version": c.get("schema_version"),
            "mode": "paper_mode_only",
            "status": "BLOCKED" if failures else "SKIPPED_NO_TRADE",
            "execution_allowed": False,
            "fail_reasons": sorted(set(failures)),
            "checked_fields": checked_fields,
            "non_authorizing": True,
        }

    artifact_id = _require_path(request, "decision_artifact_id", failures)
    checked_fields.append("decision_artifact_id")
    if artifact_id is not None and not _is_non_empty_string(artifact_id):
        failures.append("missing_decision_artifact_id")
    if artifact_id is None:
        failures.append("missing_decision_artifact_id")

    paper_enabled = _require_path(request, "paper_execution_enabled", failures)
    checked_fields.append("paper_execution_enabled")
    if paper_enabled is not True:
        failures.append("paper_execution_default_off")

    approval_id = _require_path(request, "approval.approval_id", failures)
    checked_fields.append("approval.approval_id")
    if approval_id is not None and not _is_non_empty_string(approval_id):
        failures.append("missing_paper_approval")
    if approval_id is None:
        failures.append("missing_paper_approval")

    approval_scope = _require_path(request, "approval.scope", failures)
    checked_fields.append("approval.scope")
    if approval_scope != c.get("required_approval_scope", "paper_execution_only"):
        failures.append("invalid_paper_approval_scope")

    expires = _require_path(request, "approval.expires_at_epoch_s", failures)
    checked_fields.append("approval.expires_at_epoch_s")
    if not isinstance(expires, (int, float)) or isinstance(expires, bool):
        failures.append("invalid_paper_approval_expiry")
    elif now_epoch_s is not None and float(expires) <= float(now_epoch_s):
        failures.append("expired_paper_approval")

    allowed = not failures
    return {
        "schema_version": "prism-execution-gate-evaluation-v1",
        "contract_schema_version": c.get("schema_version"),
        "mode": "paper_mode_only",
        "status": "PAPER_EXECUTION_ALLOWED" if allowed else "BLOCKED",
        "execution_allowed": allowed,
        "fail_reasons": sorted(set(failures)),
        "checked_fields": checked_fields,
        "non_authorizing": True,
    }
