from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, Iterable, Mapping, Optional

DEFAULT_CONTRACT_PATH = Path(__file__).resolve().parents[3] / "docs/project-plan/contracts/signal_eligibility_contract.json"
REQUIRED_THEOREM_ASSUMPTIONS = (
    "bounded_probability_space",
    "positive_posterior_mass",
    "finite_variance",
    "evidence_exchangeability_scope_documented",
)


def load_signal_eligibility_contract(path: str | Path = DEFAULT_CONTRACT_PATH) -> Dict[str, Any]:
    """Load the paper-mode signal eligibility contract artifact."""
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _is_non_empty_string(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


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


def evaluate_signal_eligibility(
    artifact: Mapping[str, Any],
    *,
    contract: Optional[Mapping[str, Any]] = None,
    now_epoch_s: Optional[float] = None,
) -> Dict[str, Any]:
    """Evaluate a posterior/signal artifact against the PRISM paper-mode contract.

    This is deliberately non-executing and fail-closed. It returns a compact
    eligibility result for tests and future paper-mode bundle checks; it does
    not place orders, read credentials, or authorize live use.
    """

    c = dict(contract or load_signal_eligibility_contract())
    thresholds = dict(c.get("thresholds", {}))
    failures: list[str] = []
    checked_fields: list[str] = []

    required_strings = [
        "run_id",
        "market_id",
        "posterior_artifact_id",
        "posterior_schema_version",
        "provenance.evidence_hash",
        "provenance.source_run_id",
        "provenance.feature_schema_version",
    ]
    for path in required_strings:
        value = _require_path(artifact, path, failures)
        checked_fields.append(path)
        if value is not None and not _is_non_empty_string(value):
            failures.append(f"invalid_required_field:{path}")

    numeric_paths = [
        "generated_at_epoch_s",
        "posterior.var",
    ]
    for path in numeric_paths:
        value = _require_path(artifact, path, failures)
        checked_fields.append(path)
        if value is not None and not _is_number(value):
            failures.append(f"invalid_required_field:{path}")

    probability_paths = [
        "posterior.mean_yes",
        "posterior.confidence",
        "calibration.calibration_score",
        "diagnostics.contradiction_score",
    ]
    for path in probability_paths:
        value = _require_path(artifact, path, failures)
        checked_fields.append(path)
        if value is not None and not _is_probability(value):
            failures.append(f"invalid_probability_or_variance:{path}")

    var = _require_path(artifact, "posterior.var", failures)
    if _is_number(var):
        if float(var) < 0.0:
            failures.append("invalid_probability_or_variance:posterior.var")
        if float(var) > float(thresholds.get("max_posterior_variance", 1.0)):
            failures.append("posterior_variance_above_threshold")

    generated_at = _require_path(artifact, "generated_at_epoch_s", failures)
    if now_epoch_s is not None and _is_number(generated_at):
        age_s = float(now_epoch_s) - float(generated_at)
        if age_s < 0:
            failures.append("invalid_generated_at_epoch_s")
        elif age_s > float(thresholds.get("max_posterior_age_s", 0.0)):
            failures.append("stale_posterior")

    confidence = _require_path(artifact, "posterior.confidence", failures)
    if _is_probability(confidence) and float(confidence) < float(thresholds.get("min_confidence", 0.0)):
        failures.append("low_confidence")

    calibration = _require_path(artifact, "calibration.calibration_score", failures)
    if _is_probability(calibration) and float(calibration) < float(thresholds.get("min_calibration_score", 0.0)):
        failures.append("low_calibration_score")

    contradiction = _require_path(artifact, "diagnostics.contradiction_score", failures)
    if _is_probability(contradiction) and float(contradiction) > float(thresholds.get("max_contradiction_score", 1.0)):
        failures.append("contradictory_evidence")

    assumptions = artifact.get("theorem_assumptions")
    checked_fields.append("theorem_assumptions")
    if not isinstance(assumptions, Mapping):
        failures.append("missing_required_field:theorem_assumptions")
    else:
        for name in REQUIRED_THEOREM_ASSUMPTIONS:
            checked_fields.append(f"theorem_assumptions.{name}")
            if assumptions.get(name) is not True:
                failures.append(f"invalid_theorem_assumption:{name}")

    eligible = not failures
    return {
        "schema_version": "prism-signal-eligibility-evaluation-v1",
        "contract_schema_version": c.get("schema_version"),
        "mode": "paper_mode_only",
        "eligible": eligible,
        "status": "ELIGIBLE" if eligible else "BLOCKED",
        "fail_reasons": sorted(set(failures)),
        "checked_fields": checked_fields,
        "non_authorizing": True,
    }


def fail_reasons_for(artifact: Mapping[str, Any], *, now_epoch_s: Optional[float] = None) -> Iterable[str]:
    return evaluate_signal_eligibility(artifact, now_epoch_s=now_epoch_s)["fail_reasons"]
