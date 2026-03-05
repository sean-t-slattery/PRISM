"""Director-owned boundary schemas for isolated vertical routing.

These schemas are the ONLY allowed contract for moving information between
verticals. Vertical packages (prism_kalshi, prism_research) must not import
from each other; they may emit plain dict payloads that the director validates
here.

No secrets should ever appear in validated messages. The director router will
apply redaction as a defense-in-depth layer.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple


SCHEMA_VERSIONS: Dict[str, str] = {
    "MarketEventBatch": "1.0",
    "ActiveMarketSet": "1.0",
    "EvidenceUpdate": "1.0",
    "PosteriorState": "1.0",
    "LiveMetrics": "1.0",
    "RedactedDiagnosticsSummary": "1.0",
    "FrozenArtifact": "1.0",
    "ResearchAdvisory": "1.0",
}


class SchemaValidationError(ValueError):
    pass


def _require_keys(d: Mapping[str, Any], keys: Sequence[str], ctx: str) -> None:
    missing = [k for k in keys if k not in d]
    if missing:
        raise SchemaValidationError(f"{ctx}: missing keys: {missing}")


def _require_type(name: str, v: Any, t: Any, ctx: str) -> None:
    if not isinstance(v, t):
        raise SchemaValidationError(f"{ctx}: field '{name}' expected {t}, got {type(v)}")


def _require_nonempty_str(name: str, v: Any, ctx: str) -> None:
    _require_type(name, v, str, ctx)
    if not v.strip():
        raise SchemaValidationError(f"{ctx}: field '{name}' must be non-empty")


def _require_number(name: str, v: Any, ctx: str) -> None:
    if not isinstance(v, (int, float)):
        raise SchemaValidationError(f"{ctx}: field '{name}' expected number, got {type(v)}")


def validate_market_event_batch(d: Mapping[str, Any]) -> Dict[str, Any]:
    ctx = "MarketEventBatch"
    _require_keys(d, ["run_id", "market_id", "ts_min", "ts_max", "events"], ctx)
    _require_nonempty_str("run_id", d["run_id"], ctx)
    _require_nonempty_str("market_id", d["market_id"], ctx)
    _require_number("ts_min", d["ts_min"], ctx)
    _require_number("ts_max", d["ts_max"], ctx)
    _require_type("events", d["events"], list, ctx)
    # events are opaque to research; keep minimal shape check.
    for i, ev in enumerate(d["events"]):
        if not isinstance(ev, dict):
            raise SchemaValidationError(f"{ctx}: events[{i}] must be object")
    return dict(d)


def validate_active_market_set(d: Mapping[str, Any]) -> Dict[str, Any]:
    ctx = "ActiveMarketSet"
    _require_keys(d, ["run_id", "added", "removed"], ctx)
    _require_nonempty_str("run_id", d["run_id"], ctx)
    _require_type("added", d["added"], list, ctx)
    _require_type("removed", d["removed"], list, ctx)
    return dict(d)


def validate_evidence_update(d: Mapping[str, Any]) -> Dict[str, Any]:
    ctx = "EvidenceUpdate"
    _require_keys(d, ["run_id", "market_id", "t", "y_eff", "n_eff", "feature_summary"], ctx)
    _require_nonempty_str("run_id", d["run_id"], ctx)
    _require_nonempty_str("market_id", d["market_id"], ctx)
    _require_number("t", d["t"], ctx)
    _require_number("y_eff", d["y_eff"], ctx)
    _require_number("n_eff", d["n_eff"], ctx)
    if d["y_eff"] < 0 or d["n_eff"] < 0:
        raise SchemaValidationError(f"{ctx}: y_eff and n_eff must be non-negative")
    if d["y_eff"] > d["n_eff"]:
        raise SchemaValidationError(f"{ctx}: invariant violated: y_eff > n_eff")
    if not isinstance(d["feature_summary"], dict):
        raise SchemaValidationError(f"{ctx}: feature_summary must be object")
    return dict(d)


def validate_posterior_state(d: Mapping[str, Any]) -> Dict[str, Any]:
    ctx = "PosteriorState"
    _require_keys(d, ["run_id", "market_id", "t", "alpha", "beta", "mean", "var"], ctx)
    _require_nonempty_str("run_id", d["run_id"], ctx)
    _require_nonempty_str("market_id", d["market_id"], ctx)
    for k in ["t", "alpha", "beta", "mean", "var"]:
        _require_number(k, d[k], ctx)
    if d["alpha"] <= 0 or d["beta"] <= 0:
        raise SchemaValidationError(f"{ctx}: alpha and beta must be positive")
    return dict(d)


def validate_live_metrics(d: Mapping[str, Any]) -> Dict[str, Any]:
    ctx = "LiveMetrics"
    _require_keys(d, ["run_id", "market_id", "t", "latency_ms", "data_quality_flags", "score_proxy"], ctx)
    _require_nonempty_str("run_id", d["run_id"], ctx)
    _require_nonempty_str("market_id", d["market_id"], ctx)
    _require_number("t", d["t"], ctx)
    _require_number("latency_ms", d["latency_ms"], ctx)
    _require_type("data_quality_flags", d["data_quality_flags"], list, ctx)
    _require_number("score_proxy", d["score_proxy"], ctx)
    return dict(d)


def validate_redacted_diagnostics_summary(d: Mapping[str, Any]) -> Dict[str, Any]:
    ctx = "RedactedDiagnosticsSummary"
    _require_keys(d, ["run_id", "market_id", "t", "stability_flags", "drift_flags"], ctx)
    _require_nonempty_str("run_id", d["run_id"], ctx)
    _require_nonempty_str("market_id", d["market_id"], ctx)
    _require_number("t", d["t"], ctx)
    _require_type("stability_flags", d["stability_flags"], list, ctx)
    _require_type("drift_flags", d["drift_flags"], list, ctx)
    return dict(d)


def validate_frozen_artifact(d: Mapping[str, Any]) -> Dict[str, Any]:
    ctx = "FrozenArtifact"
    _require_keys(d, ["artifact_id", "checksum", "created_at", "description"], ctx)
    _require_nonempty_str("artifact_id", d["artifact_id"], ctx)
    _require_nonempty_str("checksum", d["checksum"], ctx)
    _require_nonempty_str("created_at", d["created_at"], ctx)
    _require_nonempty_str("description", d["description"], ctx)
    return dict(d)


def validate_research_advisory(d: Mapping[str, Any]) -> Dict[str, Any]:
    ctx = "ResearchAdvisory"
    _require_keys(d, ["artifact_id", "market_id", "flags", "notes"], ctx)
    _require_nonempty_str("artifact_id", d["artifact_id"], ctx)
    _require_nonempty_str("market_id", d["market_id"], ctx)
    _require_type("flags", d["flags"], list, ctx)
    _require_type("notes", d["notes"], str, ctx)
    return dict(d)


VALIDATORS = {
    "MarketEventBatch": validate_market_event_batch,
    "ActiveMarketSet": validate_active_market_set,
    "EvidenceUpdate": validate_evidence_update,
    "PosteriorState": validate_posterior_state,
    "LiveMetrics": validate_live_metrics,
    "RedactedDiagnosticsSummary": validate_redacted_diagnostics_summary,
    "FrozenArtifact": validate_frozen_artifact,
    "ResearchAdvisory": validate_research_advisory,
}


def validate_message(message_type: str, payload: Mapping[str, Any]) -> Dict[str, Any]:
    if message_type not in VALIDATORS:
        raise SchemaValidationError(f"Unknown message_type: {message_type}")
    return VALIDATORS[message_type](payload)
