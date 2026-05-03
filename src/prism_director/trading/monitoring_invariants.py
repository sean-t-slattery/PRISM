from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, Mapping, Optional

DEFAULT_MONITORING_INVARIANT_CONTRACT_PATH = (
    Path(__file__).resolve().parents[3] / "docs/project-plan/contracts/monitoring_invariant_contract.json"
)

STATUS_RANK = {
    "OK": 0,
    "DEGRADED": 1,
    "ALERT": 2,
    "BLOCKED": 3,
    "UNAUTHORIZED": 4,
    "SAFE_STOP": 5,
}


def load_monitoring_invariant_contract(path: str | Path = DEFAULT_MONITORING_INVARIANT_CONTRACT_PATH) -> Dict[str, Any]:
    """Load the PRISM paper-mode monitoring-invariant contract artifact."""
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _is_non_empty_string(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _is_probability(value: Any) -> bool:
    return _is_number(value) and 0.0 <= float(value) <= 1.0


def _is_non_negative_integer(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value >= 0


def _require_path(payload: Mapping[str, Any], dotted_path: str, failures: list[str]) -> Optional[Any]:
    cur: Any = payload
    for part in dotted_path.split("."):
        if not isinstance(cur, Mapping) or part not in cur:
            failures.append(f"missing_required_field:{dotted_path}")
            return None
        cur = cur[part]
    return cur


def _promote_status(current: str, candidate: str) -> str:
    return candidate if STATUS_RANK[candidate] > STATUS_RANK[current] else current


def evaluate_monitoring_invariants(
    snapshot: Mapping[str, Any],
    *,
    contract: Optional[Mapping[str, Any]] = None,
    now_epoch_s: Optional[float] = None,
) -> Dict[str, Any]:
    """Evaluate paper-mode monitoring invariants without live reads or writes.

    The B6 contract is a pure classifier. It distinguishes OK, DEGRADED,
    ALERT, BLOCKED, UNAUTHORIZED, and SAFE_STOP dispositions for future
    paper-mode bundles. It never imports exchange clients, places orders, or
    authorizes runtime expansion.
    """

    c = dict(contract or load_monitoring_invariant_contract())
    thresholds = dict(c.get("thresholds", {}))
    failures: list[str] = []
    reasons: list[str] = []
    checked_fields: list[str] = []
    status = "OK"

    if c.get("mode") != "paper_mode_only":
        failures.append("contract_not_paper_mode_only")
        status = _promote_status(status, "BLOCKED")
    if c.get("non_authorizing") is not True:
        failures.append("contract_not_non_authorizing")
        status = _promote_status(status, "BLOCKED")

    for path in ["run_id", "monitor_snapshot_id"]:
        value = _require_path(snapshot, path, failures)
        checked_fields.append(path)
        if value is not None and not _is_non_empty_string(value):
            failures.append(f"invalid_required_field:{path}")
            status = _promote_status(status, "BLOCKED")

    heartbeat = _require_path(snapshot, "heartbeat.last_seen_epoch_s", failures)
    checked_fields.append("heartbeat.last_seen_epoch_s")
    if heartbeat is not None and not _is_number(heartbeat):
        failures.append("invalid_required_field:heartbeat.last_seen_epoch_s")
        status = _promote_status(status, "BLOCKED")
    elif now_epoch_s is not None and _is_number(heartbeat):
        age_s = float(now_epoch_s) - float(heartbeat)
        if age_s < 0:
            failures.append("invalid_heartbeat_timestamp")
            status = _promote_status(status, "BLOCKED")
        elif age_s > float(thresholds.get("max_heartbeat_age_s", 0.0)):
            reasons.append("stale_heartbeat")
            status = _promote_status(status, "BLOCKED")

    reconciliation_status = _require_path(snapshot, "reconciliation.status", failures)
    checked_fields.append("reconciliation.status")
    if reconciliation_status != "PASS":
        reasons.append("reconciliation_mismatch")
        status = _promote_status(status, "BLOCKED")

    mismatch_count = _require_path(snapshot, "reconciliation.mismatch_count", failures)
    checked_fields.append("reconciliation.mismatch_count")
    if mismatch_count is not None and (not isinstance(mismatch_count, int) or isinstance(mismatch_count, bool)):
        failures.append("invalid_required_field:reconciliation.mismatch_count")
        status = _promote_status(status, "BLOCKED")
    elif isinstance(mismatch_count, int) and mismatch_count != 0:
        reasons.append("reconciliation_mismatch")
        status = _promote_status(status, "BLOCKED")

    feed_ts = _require_path(snapshot, "feed.last_update_epoch_s", failures)
    checked_fields.append("feed.last_update_epoch_s")
    if feed_ts is not None and not _is_number(feed_ts):
        failures.append("invalid_required_field:feed.last_update_epoch_s")
        status = _promote_status(status, "BLOCKED")
    elif now_epoch_s is not None and _is_number(feed_ts):
        age_s = float(now_epoch_s) - float(feed_ts)
        if age_s < 0:
            failures.append("invalid_feed_timestamp")
            status = _promote_status(status, "BLOCKED")
        elif age_s > float(thresholds.get("max_feed_age_s", 0.0)):
            reasons.append("stale_feed")
            status = _promote_status(status, "BLOCKED")

    contradiction = _require_path(snapshot, "feed.contradiction_score", failures)
    checked_fields.append("feed.contradiction_score")
    if contradiction is not None and not _is_probability(contradiction):
        failures.append("invalid_required_field:feed.contradiction_score")
        status = _promote_status(status, "BLOCKED")
    elif _is_probability(contradiction):
        if float(contradiction) >= float(thresholds.get("safe_stop_contradiction_score", 1.0)):
            reasons.append("feed_contradiction_safe_stop")
            status = _promote_status(status, "SAFE_STOP")
        elif float(contradiction) >= float(thresholds.get("alert_contradiction_score", 1.0)):
            reasons.append("feed_contradiction_alert")
            status = _promote_status(status, "ALERT")

    runtime_status = _require_path(snapshot, "runtime.status", failures)
    checked_fields.append("runtime.status")
    if runtime_status == "DEGRADED":
        reasons.append("runtime_degraded")
        status = _promote_status(status, "DEGRADED")
    elif runtime_status == "BLOCKED":
        reasons.append("runtime_blocked")
        status = _promote_status(status, "BLOCKED")
    elif runtime_status == "UNAUTHORIZED":
        reasons.append("runtime_unauthorized")
        status = _promote_status(status, "UNAUTHORIZED")
    elif runtime_status != "OK":
        failures.append("invalid_required_field:runtime.status")
        status = _promote_status(status, "BLOCKED")

    error_rate = _require_path(snapshot, "alerts.error_rate", failures)
    checked_fields.append("alerts.error_rate")
    if error_rate is not None and not _is_probability(error_rate):
        failures.append("invalid_required_field:alerts.error_rate")
        status = _promote_status(status, "BLOCKED")
    elif _is_probability(error_rate):
        if float(error_rate) >= float(thresholds.get("safe_stop_error_rate", 1.0)):
            reasons.append("error_rate_safe_stop")
            status = _promote_status(status, "SAFE_STOP")
        elif float(error_rate) >= float(thresholds.get("alert_error_rate", 1.0)):
            reasons.append("alert_threshold_exceeded")
            status = _promote_status(status, "ALERT")

    open_alert_count = _require_path(snapshot, "alerts.open_alert_count", failures)
    checked_fields.append("alerts.open_alert_count")
    if open_alert_count is not None and not _is_non_negative_integer(open_alert_count):
        failures.append("invalid_required_field:alerts.open_alert_count")
        status = _promote_status(status, "BLOCKED")
    elif _is_non_negative_integer(open_alert_count):
        if open_alert_count >= int(thresholds.get("safe_stop_open_alert_count", 999999)):
            reasons.append("open_alert_count_safe_stop")
            status = _promote_status(status, "SAFE_STOP")
        elif open_alert_count >= int(thresholds.get("alert_open_alert_count", 999999)):
            reasons.append("alert_threshold_exceeded")
            status = _promote_status(status, "ALERT")

    for path in ["safe_stop.active", "safe_stop.requires_manual_reset", "safe_stop.manual_reset_completed"]:
        value = _require_path(snapshot, path, failures)
        checked_fields.append(path)
        if value is not None and not isinstance(value, bool):
            failures.append(f"invalid_required_field:{path}")
            status = _promote_status(status, "BLOCKED")

    safe_stop = snapshot.get("safe_stop") if isinstance(snapshot.get("safe_stop"), Mapping) else {}
    if isinstance(safe_stop, Mapping):
        if safe_stop.get("active") is True:
            reasons.append("safe_stop_active")
            status = _promote_status(status, "SAFE_STOP")
        if safe_stop.get("requires_manual_reset") is True and safe_stop.get("manual_reset_completed") is not True:
            reasons.append("manual_reset_required")
            status = _promote_status(status, "SAFE_STOP")

    if failures:
        status = _promote_status(status, "BLOCKED")

    return {
        "schema_version": "prism-monitoring-invariant-evaluation-v1",
        "contract_schema_version": c.get("schema_version"),
        "mode": "paper_mode_only",
        "status": status,
        "monitoring_ok": status == "OK",
        "degraded_mode": status in {"DEGRADED", "ALERT", "BLOCKED", "UNAUTHORIZED", "SAFE_STOP"},
        "allow_strategy_output": status not in {"BLOCKED", "UNAUTHORIZED", "SAFE_STOP"},
        "manual_reset_required": status == "SAFE_STOP",
        "fail_reasons": sorted(set(failures + reasons)),
        "checked_fields": checked_fields,
        "non_authorizing": True,
    }
