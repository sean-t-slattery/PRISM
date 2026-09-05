from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Dict, Mapping, Optional, Sequence


DEFAULT_ARTIFACT_REQUIREMENT_CONTRACT_PATH = (
    Path(__file__).resolve().parents[3]
    / "docs/project-plan/contracts/artifact_requirement_contract.json"
)


def load_artifact_requirement_contract(
    path: str | Path = DEFAULT_ARTIFACT_REQUIREMENT_CONTRACT_PATH,
) -> Dict[str, Any]:
    """Load the B7 paper-mode artifact-requirement contract."""
    return json.loads(Path(path).read_text(encoding="utf-8"))


def canonical_json(value: Any) -> str:
    """Return the stable JSON representation used for artifact hashes and IDs."""
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def _sha256(value: Any) -> str:
    return hashlib.sha256(canonical_json(value).encode("utf-8")).hexdigest()


def deterministic_artifact_id(run_id: str, artifact_type: str, payload: Mapping[str, Any]) -> str:
    """Derive a stable artifact ID from the immutable payload identity."""
    digest = _sha256(
        {"run_id": run_id, "artifact_type": artifact_type, "payload": dict(payload)}
    )
    return f"prismart_{artifact_type}_{digest[:16]}"


def deterministic_manifest_id(run_id: str, artifacts: Sequence[Mapping[str, Any]]) -> str:
    """Derive a stable manifest ID from its ordered artifact identity records."""
    identity = {
        "run_id": run_id,
        "artifacts": [
            {
                "artifact_id": artifact.get("artifact_id"),
                "artifact_type": artifact.get("artifact_type"),
                "content_sha256": artifact.get("content_sha256"),
            }
            for artifact in artifacts
        ],
    }
    return f"prismmanifest_{_sha256(identity)[:16]}"


def _is_non_empty_string(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _require_mapping(
    value: Any, field: str, failures: list[str]
) -> Optional[Mapping[str, Any]]:
    if not isinstance(value, Mapping):
        failures.append(f"missing_required_field:{field}")
        return None
    return value


def _check_artifact(
    artifact: Any,
    *,
    run_id: str,
    expected_type: str,
    expected_dependencies: Sequence[str],
    failures: list[str],
) -> Optional[Mapping[str, Any]]:
    record = _require_mapping(artifact, f"artifact:{expected_type}", failures)
    if record is None:
        return None

    artifact_type = record.get("artifact_type")
    if artifact_type != expected_type:
        failures.append("invalid_artifact_order")

    payload = record.get("payload")
    if not isinstance(payload, Mapping):
        failures.append("invalid_artifact_payload")
        return record

    content_hash = record.get("content_sha256")
    if content_hash != _sha256(payload):
        failures.append("content_hash_mismatch")

    artifact_id = record.get("artifact_id")
    expected_id = deterministic_artifact_id(run_id, expected_type, payload)
    if artifact_id != expected_id:
        failures.append("nondeterministic_artifact_id")

    dependencies = record.get("depends_on")
    if dependencies != list(expected_dependencies):
        failures.append("broken_lineage")

    return record


def evaluate_artifact_requirements(
    manifest: Mapping[str, Any],
    *,
    contract: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]:
    """Fail-closed static validation of paper-mode research artifact lineage.

    The B7 evaluator only validates in-memory mappings and contract metadata. It
    never opens exchange clients, reads credentials, or authorizes an order.
    """

    c = dict(contract or load_artifact_requirement_contract())
    failures: list[str] = []
    checked_fields: list[str] = []

    if c.get("mode") != "paper_mode_only":
        failures.append("contract_not_paper_mode_only")
    if c.get("non_authorizing") is not True:
        failures.append("contract_not_non_authorizing")

    run_id = manifest.get("run_id")
    checked_fields.append("run_id")
    if not _is_non_empty_string(run_id):
        failures.append("invalid_run_id")
        run_id = ""

    for field in ("mode", "non_authorizing", "live_write_requested", "order_placement_requested"):
        checked_fields.append(field)
    if manifest.get("mode") != "paper_mode_only":
        failures.append("non_paper_mode")
    if manifest.get("non_authorizing") is not True:
        failures.append("manifest_not_non_authorizing")
    if manifest.get("live_write_requested") is not False:
        failures.append("live_write_requested")
    if manifest.get("order_placement_requested") is not False:
        failures.append("order_placement_requested")

    artifacts = manifest.get("artifacts")
    checked_fields.append("artifacts")
    expected_types = list(c.get("artifact_types_in_lineage_order", []))
    if not isinstance(artifacts, list) or len(artifacts) != len(expected_types):
        failures.append("invalid_artifact_chain")
        artifacts = []

    checked_artifacts: list[Mapping[str, Any]] = []
    previous_ids: list[str] = []
    for index, expected_type in enumerate(expected_types):
        if index >= len(artifacts):
            failures.append(f"missing_artifact:{expected_type}")
            continue
        expected_dependencies = previous_ids[-1:] if previous_ids else []
        record = _check_artifact(
            artifacts[index],
            run_id=run_id,
            expected_type=expected_type,
            expected_dependencies=expected_dependencies,
            failures=failures,
        )
        if record is not None:
            checked_artifacts.append(record)
            artifact_id = record.get("artifact_id")
            if _is_non_empty_string(artifact_id):
                previous_ids.append(artifact_id)

    manifest_id = manifest.get("manifest_id")
    checked_fields.append("manifest_id")
    if manifest_id != deterministic_manifest_id(run_id, checked_artifacts):
        failures.append("nondeterministic_manifest_id")

    retention = manifest.get("retention")
    checked_fields.append("retention")
    if not isinstance(retention, Mapping) or (
        retention.get("immutable") is not True
        or retention.get("overwrite_policy") != "append_or_new_artifact_id"
        or retention.get("retention_class") != "permanent_research_lineage"
    ):
        failures.append("invalid_retention")

    required_paths = dict(c.get("required_paths", {}))
    current_truth_update = manifest.get("current_truth_update")
    checked_fields.append("current_truth_update")
    if not isinstance(current_truth_update, Mapping) or (
        current_truth_update.get("required") is not True
        or current_truth_update.get("status_board_path") != required_paths.get("status_board")
        or current_truth_update.get("verification_matrix_path")
        != required_paths.get("verification_matrix")
    ):
        failures.append("missing_current_truth_update")

    stale_claim_demotion = manifest.get("stale_claim_demotion")
    checked_fields.append("stale_claim_demotion")
    if not isinstance(stale_claim_demotion, Mapping) or (
        stale_claim_demotion.get("required") is not True
        or stale_claim_demotion.get("stale_claims_reviewed") is not True
        or stale_claim_demotion.get("historical_supersession_path")
        != required_paths.get("historical_supersession")
    ):
        failures.append("missing_stale_claim_demotion")

    return {
        "schema_version": "prism-artifact-requirement-evaluation-v1",
        "contract_schema_version": c.get("schema_version"),
        "mode": "paper_mode_only",
        "status": "VALID" if not failures else "BLOCKED",
        "artifact_chain_valid": not failures,
        "fail_reasons": sorted(set(failures)),
        "checked_fields": checked_fields,
        "non_authorizing": True,
    }
