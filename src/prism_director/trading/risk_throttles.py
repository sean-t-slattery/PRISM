from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, Mapping, Optional

DEFAULT_RISK_THROTTLE_CONTRACT_PATH = (
    Path(__file__).resolve().parents[3] / "docs/project-plan/contracts/risk_throttle_contract.json"
)


def load_risk_throttle_contract(path: str | Path = DEFAULT_RISK_THROTTLE_CONTRACT_PATH) -> Dict[str, Any]:
    """Load the paper-mode risk-throttle contract artifact."""
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _is_non_empty_string(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _is_non_negative_number(value: Any) -> bool:
    return _is_number(value) and float(value) >= 0.0


def _is_positive_number(value: Any) -> bool:
    return _is_number(value) and float(value) > 0.0


def _is_probability(value: Any) -> bool:
    return _is_number(value) and 0.0 <= float(value) <= 1.0


def _require_path(payload: Mapping[str, Any], dotted_path: str, failures: list[str]) -> Optional[Any]:
    cur: Any = payload
    for part in dotted_path.split("."):
        if not isinstance(cur, Mapping) or part not in cur:
            failures.append(f"missing_required_field:{dotted_path}")
            return None
        cur = cur[part]
    return cur


def _confidence_notional_limit(confidence: float, tiers: Any) -> float:
    rows = [row for row in tiers if isinstance(row, Mapping)]
    rows.sort(key=lambda row: float(row.get("min_confidence", 0.0)), reverse=True)
    for row in rows:
        if confidence >= float(row.get("min_confidence", 0.0)):
            return float(row.get("max_notional", 0.0))
    return 0.0


def evaluate_risk_throttles(
    candidate: Mapping[str, Any],
    *,
    contract: Optional[Mapping[str, Any]] = None,
    now_epoch_s: Optional[float] = None,
) -> Dict[str, Any]:
    """Evaluate paper-mode risk throttles without sizing or placing orders.

    The B4 contract is deliberately fixture-only and non-authorizing. It checks
    hard throttle fields and returns a pass/fail decision for future paper-mode
    bundle checks; it never imports exchange clients or creates execution
    instructions.
    """

    c = dict(contract or load_risk_throttle_contract())
    limits = dict(c.get("limits", {}))
    failures: list[str] = []
    checked_fields: list[str] = []

    if c.get("mode") != "paper_mode_only":
        failures.append("contract_not_paper_mode_only")
    if c.get("non_authorizing") is not True:
        failures.append("contract_not_non_authorizing")

    for path in ["run_id", "market_id"]:
        value = _require_path(candidate, path, failures)
        checked_fields.append(path)
        if value is not None and not _is_non_empty_string(value):
            failures.append(f"invalid_required_field:{path}")

    non_negative_number_paths = [
        "proposed_notional",
        "proposed_size",
        "existing_total_notional",
        "existing_market_notional",
    ]
    values: dict[str, Any] = {}
    for path in non_negative_number_paths:
        value = _require_path(candidate, path, failures)
        values[path] = value
        checked_fields.append(path)
        if value is not None and not _is_non_negative_number(value):
            failures.append(f"invalid_required_field:{path}")

    open_market_count = _require_path(candidate, "open_market_count", failures)
    checked_fields.append("open_market_count")
    if not isinstance(open_market_count, int) or isinstance(open_market_count, bool) or open_market_count < 0:
        failures.append("invalid_required_field:open_market_count")

    account_equity = _require_path(candidate, "account_equity", failures)
    checked_fields.append("account_equity")
    if account_equity is not None and not _is_positive_number(account_equity):
        failures.append("invalid_required_field:account_equity")

    probability_paths = ["current_drawdown_pct", "error_rate", "posterior_confidence"]
    for path in probability_paths:
        value = _require_path(candidate, path, failures)
        values[path] = value
        checked_fields.append(path)
        if value is not None and not _is_probability(value):
            failures.append(f"invalid_required_field:{path}")

    generated_at = _require_path(candidate, "data_generated_at_epoch_s", failures)
    checked_fields.append("data_generated_at_epoch_s")
    if generated_at is not None and not _is_number(generated_at):
        failures.append("invalid_required_field:data_generated_at_epoch_s")

    for path in ["safe_stop.active", "safe_stop.requires_manual_reset", "safe_stop.manual_reset_completed"]:
        value = _require_path(candidate, path, failures)
        values[path] = value
        checked_fields.append(path)
        if value is not None and not isinstance(value, bool):
            failures.append(f"invalid_required_field:{path}")

    proposed_notional = values.get("proposed_notional")
    proposed_size = values.get("proposed_size")
    existing_total = values.get("existing_total_notional")
    existing_market = values.get("existing_market_notional")

    if _is_non_negative_number(proposed_notional):
        if float(proposed_notional) > float(limits.get("max_notional_per_order", 0.0)):
            failures.append("max_notional_per_order_exceeded")
        confidence = values.get("posterior_confidence")
        if _is_probability(confidence):
            allowed_by_confidence = _confidence_notional_limit(float(confidence), c.get("confidence_position_limits", []))
            if float(proposed_notional) > allowed_by_confidence:
                failures.append("confidence_position_limit_exceeded")

    if _is_non_negative_number(proposed_size) and float(proposed_size) > float(limits.get("max_order_size", 0.0)):
        failures.append("max_order_size_exceeded")

    if _is_non_negative_number(existing_total) and _is_non_negative_number(proposed_notional):
        if float(existing_total) + float(proposed_notional) > float(limits.get("max_total_notional", 0.0)):
            failures.append("max_total_notional_exceeded")

    if isinstance(open_market_count, int) and not isinstance(open_market_count, bool):
        if open_market_count > int(limits.get("max_open_markets", 0)):
            failures.append("max_open_markets_exceeded")

    if (
        _is_non_negative_number(existing_market)
        and _is_non_negative_number(proposed_notional)
        and _is_positive_number(account_equity)
    ):
        concentration = (float(existing_market) + float(proposed_notional)) / float(account_equity)
        if concentration > float(limits.get("max_market_concentration_pct", 0.0)):
            failures.append("market_concentration_exceeded")

    drawdown = values.get("current_drawdown_pct")
    if _is_probability(drawdown) and float(drawdown) > float(limits.get("max_drawdown_pct", 0.0)):
        failures.append("drawdown_limit_exceeded")

    error_rate = values.get("error_rate")
    if _is_probability(error_rate) and float(error_rate) > float(limits.get("max_error_rate", 0.0)):
        failures.append("error_rate_limit_exceeded")

    if now_epoch_s is not None and _is_number(generated_at):
        age_s = float(now_epoch_s) - float(generated_at)
        if age_s < 0:
            failures.append("invalid_data_generated_at_epoch_s")
        elif age_s > float(limits.get("max_data_age_s", 0.0)):
            failures.append("stale_data_safe_stop")

    if values.get("safe_stop.active") is True:
        failures.append("safe_stop_active")
    if values.get("safe_stop.requires_manual_reset") is True and values.get("safe_stop.manual_reset_completed") is not True:
        failures.append("manual_reset_required_after_safe_stop")

    allowed = not failures
    return {
        "schema_version": "prism-risk-throttle-evaluation-v1",
        "contract_schema_version": c.get("schema_version"),
        "mode": "paper_mode_only",
        "status": "THROTTLE_PASS" if allowed else "BLOCKED",
        "risk_allowed": allowed,
        "fail_reasons": sorted(set(failures)),
        "checked_fields": checked_fields,
        "numeric_default_policy": c.get("numeric_default_policy"),
        "non_authorizing": True,
    }
