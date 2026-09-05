"""Fail-closed validation for A2.0 model-semantics artifacts.

The validator checks whether a packet is complete enough to be reviewed.  It
does not evaluate predictive skill and it cannot turn an unresolved assumption
into a model approval.  In particular, a non-independent review can only
return a blocking state, never a pass.
"""

from __future__ import annotations

from typing import Any, Mapping, Sequence


SPEC_REQUIRED_FIELDS = (
    "artifact_type",
    "model_family_id",
    "outcome_definition",
    "information_set",
    "forecast_target",
    "price_baseline",
    "terms",
)
TERM_REQUIRED_FIELDS = (
    "id",
    "code_reference",
    "claimed_role",
    "decision_time_mapping",
    "identification_requirement",
    "observable_implication",
    "falsification_test",
    "current_status",
)
LEDGER_REQUIRED_FIELDS = (
    "id",
    "claim",
    "owner_role",
    "observable_implication",
    "pre_registered_test",
    "required_data",
    "current_status",
    "failure_action",
)
BLOCKING_STATUSES = frozenset({"UNTESTED", "REVISE", "RETIRE", "UNIDENTIFIED", "UNAVAILABLE"})


def _missing_fields(item: Mapping[str, Any], fields: Sequence[str]) -> list[str]:
    return [field for field in fields if item.get(field) in (None, "", [])]


def validate_semantics_spec(spec: Mapping[str, Any]) -> list[str]:
    """Return completeness and consistency errors for a model semantics spec."""

    errors = ["missing_spec_field:" + field for field in _missing_fields(spec, SPEC_REQUIRED_FIELDS)]
    terms = spec.get("terms")
    if not isinstance(terms, list) or not terms:
        return errors + ["terms_must_be_nonempty_list"]
    ids: set[str] = set()
    for index, term in enumerate(terms):
        if not isinstance(term, Mapping):
            errors.append(f"term_{index}_must_be_object")
            continue
        term_id = str(term.get("id", ""))
        if term_id in ids:
            errors.append(f"duplicate_term_id:{term_id}")
        ids.add(term_id)
        errors.extend(f"term_{term_id}_missing:{field}" for field in _missing_fields(term, TERM_REQUIRED_FIELDS))
    return errors


def validate_assumption_ledger(ledger: Mapping[str, Any]) -> list[str]:
    """Return errors for a ledger that cannot support falsification review."""

    entries = ledger.get("entries")
    if not isinstance(entries, list) or not entries:
        return ["entries_must_be_nonempty_list"]
    errors: list[str] = []
    ids: set[str] = set()
    for index, entry in enumerate(entries):
        if not isinstance(entry, Mapping):
            errors.append(f"entry_{index}_must_be_object")
            continue
        entry_id = str(entry.get("id", ""))
        if entry_id in ids:
            errors.append(f"duplicate_entry_id:{entry_id}")
        ids.add(entry_id)
        errors.extend(f"entry_{entry_id}_missing:{field}" for field in _missing_fields(entry, LEDGER_REQUIRED_FIELDS))
    return errors


def semantic_gate(
    spec: Mapping[str, Any], ledger: Mapping[str, Any], review: Mapping[str, Any]
) -> dict[str, Any]:
    """Compute the non-promoting A2.0 semantic-gate state."""

    errors = validate_semantics_spec(spec) + validate_assumption_ledger(ledger)
    entries = ledger.get("entries") if isinstance(ledger.get("entries"), list) else []
    blocking_entries = [
        str(entry.get("id"))
        for entry in entries
        if isinstance(entry, Mapping) and str(entry.get("current_status", "")).upper() in BLOCKING_STATUSES
    ]
    independent = review.get("reviewer_independent") is True
    review_verdict = str(review.get("verdict", "MISSING")).upper()
    if errors:
        state = "BLOCKED_INVALID_PACKET"
    elif not independent:
        state = "BLOCKED_NONINDEPENDENT_REVIEW"
    elif review_verdict != "PASS":
        state = "BLOCKED_REVIEW_NOT_PASS"
    elif blocking_entries:
        state = "BLOCKED_UNRESOLVED_ASSUMPTIONS"
    else:
        state = "PASS"
    return {
        "artifact_type": "A2_SEMANTIC_GATE_STATUS",
        "state": state,
        "schema_errors": errors,
        "blocking_ledger_entries": blocking_entries,
        "reviewer_independent": independent,
        "review_verdict": review_verdict,
        "promotion_effect": "NONE" if state != "PASS" else "ELIGIBLE_FOR_A2_RESEARCH_CHARTER_REVIEW",
    }
