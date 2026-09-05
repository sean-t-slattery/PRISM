"""Validate the narrow credential-scope exception for alpha-rebuild research.

The exception is deliberately incapable of converting an overprivileged venue
credential into a least-privilege pass.  It can only authorize the existing
application-enforced GET/subscription boundary for A0.2 research adjudication
and A1 public-data collection.  Any mutation or later operational gate remains
blocked.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Mapping


SCOPE_EXCEPTION_SCHEMA_VERSION = "prism.alpha_rebuild.credential_scope_exception.v1"
EXPECTED_DECISION = "APPROVED_USER_EXCEPTION_FOR_A1_RESEARCH_ONLY"
EXPECTED_RESEARCH_EFFECT = "ALLOW_A1_DATA_FOUNDATION_AFTER_INDEPENDENT_A0_REVIEW"
EXPECTED_OPERATIONAL_EFFECT = "NO_EFFECT_KEEP_A6_A7_A8_BLOCKED"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def load_scope_exception(path: Path) -> Mapping[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, Mapping):
        raise ValueError("scope exception must be a JSON object")
    return payload


def _is_sha256(value: Any) -> bool:
    return (
        isinstance(value, str)
        and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def validate_scope_exception(payload: Mapping[str, Any]) -> list[str]:
    """Return violations without weakening the underlying credential finding."""

    errors: list[str] = []
    if payload.get("schema_version") != SCOPE_EXCEPTION_SCHEMA_VERSION:
        errors.append("unsupported_schema_version")
    if payload.get("decision") != EXPECTED_DECISION:
        errors.append("invalid_decision")

    authority = payload.get("authority")
    if not isinstance(authority, Mapping) or authority.get("user_authorized") is not True:
        errors.append("missing_explicit_user_authority")

    observed = payload.get("observed_credential")
    if not isinstance(observed, Mapping):
        errors.append("missing_observed_credential")
    else:
        if set(observed.get("demo_advertised_scopes", [])) != {"read", "write"}:
            errors.append("observed_scopes_must_record_read_and_write")
        if observed.get("least_privilege_test") != "WAIVED_NOT_PASSED":
            errors.append("least_privilege_must_remain_waived_not_passed")
        if observed.get("production_account_authentication") != "FAIL_401_ENVIRONMENT_BOUND":
            errors.append("production_authentication_limit_not_preserved")

    controls = payload.get("compensating_controls")
    if not isinstance(controls, Mapping):
        errors.append("missing_compensating_controls")
    else:
        if controls.get("rest_method_allowlist") != ["GET"]:
            errors.append("rest_allowlist_must_be_get_only")
        if controls.get("websocket_command_allowlist") != ["subscribe"]:
            errors.append("websocket_allowlist_must_be_subscribe_only")
        if controls.get("connector_mutation_surface") != "RETIRED_FAIL_CLOSED":
            errors.append("connector_mutations_must_remain_retired")
        if controls.get("maximum_venue_mutations") != 0:
            errors.append("venue_mutation_limit_must_be_zero")
        if controls.get("credential_destination_policy") != "OFFICIAL_HTTPS_KALSHI_V2_HOSTS_ONLY":
            errors.append("credential_destination_policy_not_strict")

    gate_effect = payload.get("gate_effect")
    if not isinstance(gate_effect, Mapping):
        errors.append("missing_gate_effect")
    else:
        if gate_effect.get("research") != EXPECTED_RESEARCH_EFFECT:
            errors.append("invalid_research_gate_effect")
        if gate_effect.get("operational") != EXPECTED_OPERATIONAL_EFFECT:
            errors.append("invalid_operational_gate_effect")
        if gate_effect.get("alpha_or_pilot_claim") != "PROHIBITED":
            errors.append("alpha_or_pilot_claim_must_be_prohibited")

    phase_scope = payload.get("phase_scope")
    if not isinstance(phase_scope, Mapping):
        errors.append("missing_phase_scope")
    else:
        if phase_scope.get("latest_authorized_online_epoch") != "A1":
            errors.append("exception_must_end_at_a1")
        if phase_scope.get("mandatory_re_review_before") != "A6":
            errors.append("a6_re_review_boundary_missing")

    evidence = payload.get("evidence")
    if not isinstance(evidence, list) or not evidence:
        errors.append("missing_evidence")
    else:
        for index, item in enumerate(evidence):
            if not isinstance(item, Mapping):
                errors.append(f"invalid_evidence_entry:{index}")
                continue
            if not isinstance(item.get("path"), str) or not _is_sha256(item.get("sha256")):
                errors.append(f"invalid_evidence_reference:{index}")

    invalidations = payload.get("mandatory_re_review_triggers")
    if not isinstance(invalidations, list) or "BEFORE_ANY_A6_SHADOW_OPERATION" not in invalidations:
        errors.append("missing_a6_invalidation_trigger")
    if not isinstance(invalidations, list) or "BEFORE_ANY_DEMO_OR_PRODUCTION_MUTATION" not in invalidations:
        errors.append("missing_mutation_invalidation_trigger")
    return errors
