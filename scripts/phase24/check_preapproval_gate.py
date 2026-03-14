#!/usr/bin/env python3
"""Phase 24 restricted live-pilot pre-approval gate checker.

Purpose:
- Evaluate pre-approval gating inputs only.
- Emit GO/NO-GO decision with traceable reasons.
- Fail closed on missing inputs.
- Enforce explicit approval_required=true flag.

This script does NOT authorize trading and does NOT place orders.
"""

from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class Rule:
    rule_id: str
    description: str
    input_key: str | None
    evaluator: str
    threshold: Any | None
    blocking_on_fail: bool = True


RULES: list[Rule] = [
    Rule("R24-001", "Approval-required banner is explicitly enabled", "approval_required", "equals", True),
    Rule("R24-002", "Human approver identity is supplied", "approver_id", "non_empty", None),
    Rule("R24-003", "Pre-approval decision is signed", "decision_signed", "equals", True),
    Rule("R24-004", "Restricted pilot mode remains enabled", "restricted_mode", "equals", True),
    Rule("R24-005", "Capital-at-risk cap is within max_usd_cap", "capital_at_risk_usd", "lte_key", "max_usd_cap"),
    Rule("R24-006", "Daily loss limit is within approved threshold", "daily_loss_limit_usd", "lte_key", "approved_daily_loss_limit_usd"),
    Rule("R24-007", "Kill-switch test passed in last 24h", "killswitch_test_passed", "equals", True),
    Rule("R24-008", "Monitoring heartbeat is fresh", "monitoring_heartbeat_fresh", "equals", True),
    Rule("R24-009", "No unresolved Sev-1/Sev-2 incidents", "open_sev12_incidents", "equals", 0),
    Rule("R24-010", "Data freshness SLA is met", "data_freshness_sla_met", "equals", True),
    Rule("R24-011", "Paper-trading regression checks passed", "paper_regression_passed", "equals", True),
    Rule("R24-012", "Legal/compliance signoff present", "compliance_signoff", "equals", True),
    Rule("R24-013", "Runbook and on-call ack complete", "runbook_acknowledged", "equals", True),
    Rule("R24-014", "No blocked conditions listed", "blocking_conditions_count", "equals", 0),
]

REQUIRED_KEYS = {
    "approval_required",
    "approver_id",
    "decision_signed",
    "restricted_mode",
    "capital_at_risk_usd",
    "max_usd_cap",
    "daily_loss_limit_usd",
    "approved_daily_loss_limit_usd",
    "killswitch_test_passed",
    "monitoring_heartbeat_fresh",
    "open_sev12_incidents",
    "data_freshness_sla_met",
    "paper_regression_passed",
    "compliance_signoff",
    "runbook_acknowledged",
    "blocking_conditions_count",
}


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def evaluate_rule(rule: Rule, payload: dict[str, Any]) -> dict[str, Any]:
    if rule.input_key is None:
        return {
            "rule_id": rule.rule_id,
            "description": rule.description,
            "status": "FAIL",
            "reason": "rule misconfigured (no input key)",
            "blocking": rule.blocking_on_fail,
        }

    if rule.input_key not in payload:
        return {
            "rule_id": rule.rule_id,
            "description": rule.description,
            "status": "FAIL",
            "reason": f"missing input: {rule.input_key}",
            "blocking": rule.blocking_on_fail,
        }

    value = payload.get(rule.input_key)

    if rule.evaluator == "equals":
        passed = value == rule.threshold
        reason = f"value={value!r} expected={rule.threshold!r}"
    elif rule.evaluator == "non_empty":
        passed = isinstance(value, str) and bool(value.strip())
        reason = "non-empty string required"
    elif rule.evaluator == "lte_key":
        ref_key = str(rule.threshold)
        ref_value = payload.get(ref_key)
        if ref_value is None:
            return {
                "rule_id": rule.rule_id,
                "description": rule.description,
                "status": "FAIL",
                "reason": f"missing comparator input: {ref_key}",
                "blocking": rule.blocking_on_fail,
            }
        try:
            passed = float(value) <= float(ref_value)
            reason = f"value={float(value):.4f} comparator={float(ref_value):.4f}"
        except Exception:
            passed = False
            reason = f"non-numeric comparison for keys {rule.input_key}/{ref_key}"
    else:
        passed = False
        reason = f"unknown evaluator: {rule.evaluator}"

    return {
        "rule_id": rule.rule_id,
        "description": rule.description,
        "status": "PASS" if passed else "FAIL",
        "reason": reason,
        "blocking": rule.blocking_on_fail,
    }


def evaluate(payload: dict[str, Any], source: str) -> dict[str, Any]:
    missing = sorted(k for k in REQUIRED_KEYS if k not in payload)

    rule_results = [evaluate_rule(rule, payload) for rule in RULES]

    fail_reasons: list[str] = []

    if missing:
        fail_reasons.append(f"missing required input keys: {', '.join(missing)}")

    for rr in rule_results:
        if rr["status"] == "FAIL" and rr["blocking"]:
            fail_reasons.append(f"{rr['rule_id']} failed: {rr['reason']}")

    decision = "NO-GO" if fail_reasons else "GO"

    return {
        "generated_at_utc": utc_now_iso(),
        "source": source,
        "decision": decision,
        "fail_closed": True,
        "authorization_granted": False,
        "scope": "pre-approval only",
        "summary": {
            "rules_total": len(rule_results),
            "rules_failed": sum(1 for r in rule_results if r["status"] == "FAIL"),
            "missing_inputs": len(missing),
        },
        "reasons": fail_reasons or ["all blocking pre-approval rules passed"],
        "rule_results": rule_results,
        "disclaimer": "Decision output is governance pre-approval signal only and must not be interpreted as live-trading authorization.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Evaluate Phase 24 pre-approval gate")
    parser.add_argument("--input", required=True, help="Path to gating input JSON")
    parser.add_argument("--output", required=True, help="Path to output decision JSON")
    args = parser.parse_args()

    input_path = Path(args.input)
    output_path = Path(args.output)

    payload = json.loads(input_path.read_text(encoding="utf-8"))
    result = evaluate(payload, source=str(input_path))

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")

    print(f"decision={result['decision']}")
    for reason in result["reasons"]:
        print(f"- {reason}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
