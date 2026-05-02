from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, Mapping

from src.prism_director.trading.signal_eligibility import DEFAULT_CONTRACT_PATH, REQUIRED_THEOREM_ASSUMPTIONS

DEFAULT_MAPPING_PATH = Path(__file__).resolve().parents[3] / "docs/project-plan/contracts/theorem_assumption_signal_mapping.json"


def load_theorem_assumption_mapping(path: str | Path = DEFAULT_MAPPING_PATH) -> Dict[str, Any]:
    """Load the paper-mode theorem-assumption-to-signal-field mapping."""
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _load_json(path: str | Path) -> Dict[str, Any]:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _field_contract_type(contract: Mapping[str, Any], dotted_path: str) -> Any:
    cur: Any = contract.get("required_artifact_fields", {})
    for part in dotted_path.split("."):
        if not isinstance(cur, Mapping) or part not in cur:
            return None
        cur = cur[part]
    return cur


def verify_theorem_assumption_mapping(
    *,
    mapping_path: str | Path = DEFAULT_MAPPING_PATH,
    signal_contract_path: str | Path = DEFAULT_CONTRACT_PATH,
) -> Dict[str, Any]:
    """Static B2 check: no promoted theorem assumption is prose-only.

    The check is deliberately paper-mode and non-authorizing. It verifies that
    every promoted theorem assumption has a signal eligibility field, required
    pass value, artifact location, and fail-closed reason.
    """

    mapping = load_theorem_assumption_mapping(mapping_path)
    signal_contract = _load_json(signal_contract_path)
    failures: list[str] = []

    if mapping.get("mode") != "paper_mode_only":
        failures.append("mapping_not_paper_mode_only")
    if mapping.get("non_authorizing") is not True:
        failures.append("mapping_not_non_authorizing")

    rows = mapping.get("assumption_mappings")
    if not isinstance(rows, list):
        rows = []
        failures.append("missing_assumption_mappings")

    expected = set(REQUIRED_THEOREM_ASSUMPTIONS)
    seen: set[str] = set()
    for idx, row in enumerate(rows):
        if not isinstance(row, Mapping):
            failures.append(f"mapping_row_not_object:{idx}")
            continue
        assumption_id = row.get("assumption_id")
        if not isinstance(assumption_id, str) or not assumption_id:
            failures.append(f"missing_assumption_id:{idx}")
            continue
        seen.add(assumption_id)

        expected_field = f"theorem_assumptions.{assumption_id}"
        if row.get("signal_eligibility_field") != expected_field:
            failures.append(f"bad_signal_eligibility_field:{assumption_id}")
        if row.get("required_pass_value") is not True:
            failures.append(f"bad_required_pass_value:{assumption_id}")
        if row.get("failure_reason") != f"invalid_theorem_assumption:{assumption_id}":
            failures.append(f"bad_failure_reason:{assumption_id}")
        if row.get("artifact_location") != "docs/project-plan/contracts/signal_eligibility_contract.json":
            failures.append(f"bad_artifact_location:{assumption_id}")
        if not isinstance(row.get("promoted_claim"), str) or not row.get("promoted_claim", "").strip():
            failures.append(f"missing_promoted_claim:{assumption_id}")
        if not isinstance(row.get("checked_by"), str) or "evaluate_signal_eligibility" not in row.get("checked_by", ""):
            failures.append(f"missing_checked_by:{assumption_id}")

        contract_type = _field_contract_type(signal_contract, expected_field)
        if contract_type != "boolean_true":
            failures.append(f"signal_contract_field_not_boolean_true:{assumption_id}")

    for missing in sorted(expected - seen):
        failures.append(f"missing_mapping_for:{missing}")
    for extra in sorted(seen - expected):
        failures.append(f"unexpected_mapping_for:{extra}")

    return {
        "schema_version": "prism-theorem-assumption-mapping-check-v1",
        "mode": "paper_mode_only",
        "status": "PASS" if not failures else "FAIL",
        "mapped_assumptions": sorted(seen),
        "expected_assumptions": sorted(expected),
        "failures": sorted(set(failures)),
        "non_authorizing": True,
    }
