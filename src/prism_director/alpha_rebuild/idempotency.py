"""Fail-closed recovery rules for ambiguous future order submissions.

This is a pure evidence contract.  It has no connector dependency and cannot
submit, amend, decrease, or cancel an order.  It exists so a future authorized
V2 implementation cannot interpret a timeout as permission to create a fresh
client order id and send a second economic order.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping, Sequence


CONTRACT_VERSION = "prism.kalshi.order-idempotency.v1"
TRANSPORT_OUTCOMES = frozenset({"not_sent", "acknowledged", "ambiguous", "rejected"})
SAFE_RECOVERY_ACTIONS = frozenset(
    {
        "halt",
        "manual_review",
        "read_orders",
        "read_order",
        "read_fills",
        "read_positions",
        "read_user_data_timestamp",
        "fresh_external_gate",
    }
)


@dataclass(frozen=True)
class RecoveryDecision:
    disposition: str
    allowed_next_actions: tuple[str, ...]
    automatic_mutation_allowed: bool
    reason: str

    def as_dict(self) -> dict[str, Any]:
        return {
            "disposition": self.disposition,
            "allowed_next_actions": list(self.allowed_next_actions),
            "automatic_mutation_allowed": self.automatic_mutation_allowed,
            "reason": self.reason,
        }


def decide_recovery(
    *,
    transport_outcome: str,
    observed_order_ids: Sequence[str] = (),
    observed_fill_order_ids: Sequence[str] = (),
    read_reconciliation_complete: bool = False,
    http_status: int | None = None,
) -> RecoveryDecision:
    """Return the only safe next step for a future submission outcome.

    ``not_sent`` is valid only when the transport can prove no request bytes
    left the process.  Every timeout/disconnect after transmission begins is
    ``ambiguous``.  No branch authorizes an automatic venue mutation.
    """

    outcome = transport_outcome.strip().lower()
    if outcome not in TRANSPORT_OUTCOMES:
        raise ValueError(f"unsupported transport_outcome: {transport_outcome}")
    order_ids = {str(value) for value in observed_order_ids if value}
    fill_order_ids = {str(value) for value in observed_fill_order_ids if value}
    venue_evidence = order_ids | fill_order_ids

    if outcome == "acknowledged":
        return RecoveryDecision(
            disposition="DO_NOT_RETRY",
            allowed_next_actions=("read_order", "read_fills", "read_positions"),
            automatic_mutation_allowed=False,
            reason="The venue acknowledged an order; follow its lifecycle by read-only identifiers.",
        )
    if outcome == "rejected":
        if http_status == 409:
            return RecoveryDecision(
                disposition="RECONCILE_DUPLICATE_CLIENT_ID",
                allowed_next_actions=("read_orders", "read_fills", "read_user_data_timestamp", "halt"),
                automatic_mutation_allowed=False,
                reason="A duplicate client-order-id response is evidence of possible prior acceptance, not permission to retry.",
            )
        return RecoveryDecision(
            disposition="DO_NOT_RETRY",
            allowed_next_actions=("halt", "manual_review"),
            automatic_mutation_allowed=False,
            reason="A rejected intent may be revised only through a fresh externally gated decision artifact.",
        )
    if outcome == "not_sent":
        return RecoveryDecision(
            disposition="FRESH_GATE_REQUIRED",
            allowed_next_actions=("fresh_external_gate", "halt"),
            automatic_mutation_allowed=False,
            reason="Even a proven-unsent intent does not inherit authority for a later submission.",
        )
    if venue_evidence:
        return RecoveryDecision(
            disposition="DO_NOT_RETRY_RECONCILE_EXISTING",
            allowed_next_actions=("read_orders", "read_order", "read_fills", "read_positions"),
            automatic_mutation_allowed=False,
            reason="Read-side venue evidence shows the ambiguous intent may already exist or have filled.",
        )
    if not read_reconciliation_complete:
        return RecoveryDecision(
            disposition="READ_RECONCILIATION_REQUIRED",
            allowed_next_actions=("read_orders", "read_fills", "read_user_data_timestamp", "halt"),
            automatic_mutation_allowed=False,
            reason="Absence is not established until bounded order/fill pagination and freshness checks complete.",
        )
    return RecoveryDecision(
        disposition="HALT_MANUAL_REVIEW",
        allowed_next_actions=("halt", "manual_review"),
        automatic_mutation_allowed=False,
        reason="A complete read snapshot without evidence still cannot prove venue non-acceptance or authorize a retry.",
    )


def validate_idempotency_contract(contract: Mapping[str, Any]) -> list[str]:
    """Return every structural or safety violation in the JSON contract."""

    errors: list[str] = []
    if contract.get("schema_version") != CONTRACT_VERSION:
        errors.append("unsupported_schema_version")
    if contract.get("live_mutation_validation") != "NOT_RUN_NO_AUTHORITY":
        errors.append("live_mutation_validation_must_remain_not_run")
    invariants = contract.get("invariants")
    if not isinstance(invariants, list) or not invariants:
        errors.append("missing_invariants")
    scenarios = contract.get("scenarios")
    if not isinstance(scenarios, list) or not scenarios:
        errors.append("missing_scenarios")
        return errors
    seen_ids: set[str] = set()
    for index, raw in enumerate(scenarios):
        if not isinstance(raw, Mapping):
            errors.append(f"scenario_{index}_not_object")
            continue
        scenario_id = raw.get("scenario_id")
        if not isinstance(scenario_id, str) or not scenario_id:
            errors.append(f"scenario_{index}_missing_id")
        elif scenario_id in seen_ids:
            errors.append(f"duplicate_scenario_id:{scenario_id}")
        else:
            seen_ids.add(scenario_id)
        inputs = raw.get("inputs")
        expected = raw.get("expected")
        if not isinstance(inputs, Mapping) or not isinstance(expected, Mapping):
            errors.append(f"scenario_{scenario_id or index}_missing_inputs_or_expected")
            continue
        try:
            actual = decide_recovery(
                transport_outcome=str(inputs.get("transport_outcome", "")),
                observed_order_ids=tuple(inputs.get("observed_order_ids", [])),
                observed_fill_order_ids=tuple(inputs.get("observed_fill_order_ids", [])),
                read_reconciliation_complete=bool(inputs.get("read_reconciliation_complete", False)),
                http_status=inputs.get("http_status"),
            ).as_dict()
        except (TypeError, ValueError) as exc:
            errors.append(f"scenario_{scenario_id or index}_invalid:{exc}")
            continue
        for field in ("disposition", "allowed_next_actions", "automatic_mutation_allowed"):
            if actual[field] != expected.get(field):
                errors.append(f"scenario_{scenario_id or index}_mismatch:{field}")
        actions = expected.get("allowed_next_actions")
        if not isinstance(actions, list) or not set(actions) <= SAFE_RECOVERY_ACTIONS:
            errors.append(f"scenario_{scenario_id or index}_unsafe_action")
        if expected.get("automatic_mutation_allowed") is not False:
            errors.append(f"scenario_{scenario_id or index}_automatic_mutation_not_false")
    required_outcomes = {"not_sent", "acknowledged", "ambiguous", "rejected"}
    covered = {
        str(raw.get("inputs", {}).get("transport_outcome", ""))
        for raw in scenarios
        if isinstance(raw, Mapping) and isinstance(raw.get("inputs"), Mapping)
    }
    if not required_outcomes <= covered:
        errors.append("missing_transport_outcome_coverage")
    return errors
