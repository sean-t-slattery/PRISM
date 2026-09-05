"""Validation helpers for A1 point-in-time research data.

The helpers deliberately separate a *candidate* historical file from an
eligible research cohort.  A file with a posterior and a resolution label does
not become causal data merely because it is easy to load: event time, arrival
time, raw provenance, executable quotes, and resolution linkage must all be
present and auditable.
"""

from __future__ import annotations

import csv
import hashlib
import json
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Iterable, Mapping


EVENT_SCHEMA_VERSION = "prism.pit.event.v1"
REQUIRED_EVENT_FIELDS = (
    "record_id",
    "schema_version",
    "source",
    "event_type",
    "market_ticker",
    "source_event_ts",
    "arrival_ts",
    "ingested_at",
    "source_sequence",
    "payload_sha256",
    "raw_payload_ref",
)
REQUIRED_COHORT_COMPONENTS = (
    "market_event_ledger",
    "executable_quote_ledger",
    "resolution_linkage",
    "as_of_view_manifest",
)
SUPPORTED_EVENT_TYPES = frozenset({"quote", "trade", "book", "market_lifecycle", "resolution", "gap"})


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def parse_timestamp(value: Any) -> datetime:
    if not isinstance(value, str) or not value:
        raise ValueError("must be a non-empty RFC3339 timestamp")
    normalized = value[:-1] + "+00:00" if value.endswith("Z") else value
    parsed = datetime.fromisoformat(normalized)
    if parsed.tzinfo is None:
        raise ValueError("must include a timezone")
    return parsed


def validate_event_record(record: Mapping[str, Any]) -> list[str]:
    """Return all contract violations for one canonical JSONL event record."""

    violations: list[str] = []
    missing = [name for name in REQUIRED_EVENT_FIELDS if record.get(name) in (None, "")]
    if missing:
        violations.append("missing_required_fields:" + ",".join(sorted(missing)))
        return violations

    if record.get("schema_version") != EVENT_SCHEMA_VERSION:
        violations.append(f"unsupported_schema_version:{record.get('schema_version')}")
    if record.get("event_type") not in SUPPORTED_EVENT_TYPES:
        violations.append(f"unsupported_event_type:{record.get('event_type')}")
    payload_hash = record.get("payload_sha256")
    if not isinstance(payload_hash, str) or len(payload_hash) != 64 or any(ch not in "0123456789abcdef" for ch in payload_hash):
        violations.append("invalid_payload_sha256")

    parsed: dict[str, datetime] = {}
    for name in ("source_event_ts", "arrival_ts", "ingested_at"):
        try:
            parsed[name] = parse_timestamp(record.get(name))
        except ValueError as exc:
            violations.append(f"invalid_{name}:{exc}")
    if len(parsed) == 3:
        if parsed["source_event_ts"] > parsed["arrival_ts"]:
            violations.append("source_event_after_arrival")
        if parsed["arrival_ts"] > parsed["ingested_at"]:
            violations.append("arrival_after_ingestion")
    return violations


@dataclass(frozen=True)
class CandidateAudit:
    path: str
    sha256: str
    rows: int
    columns: tuple[str, ...]
    missing_canonical_fields: tuple[str, ...]
    required_cohort_components_missing: tuple[str, ...]
    resolution_labels_present: int
    source_event_timestamp_present: int
    arrival_timestamp_present: int
    executable_quote_fields_present: int

    @property
    def eligible(self) -> bool:
        return not (
            self.missing_canonical_fields
            or self.required_cohort_components_missing
            or self.arrival_timestamp_present != self.rows
            or self.executable_quote_fields_present != self.rows
        )

    def as_dict(self) -> dict[str, Any]:
        return {
            "path": self.path,
            "sha256": self.sha256,
            "rows": self.rows,
            "columns": list(self.columns),
            "missing_canonical_fields": list(self.missing_canonical_fields),
            "required_cohort_components_missing": list(self.required_cohort_components_missing),
            "resolution_labels_present": self.resolution_labels_present,
            "source_event_timestamp_present": self.source_event_timestamp_present,
            "arrival_timestamp_present": self.arrival_timestamp_present,
            "executable_quote_fields_present": self.executable_quote_fields_present,
            "eligible": self.eligible,
        }


def audit_legacy_csv(path: Path, *, required_components: Iterable[str] = REQUIRED_COHORT_COMPONENTS) -> CandidateAudit:
    """Audit a legacy CSV as a candidate without relabeling it as canonical data."""

    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        columns = tuple(reader.fieldnames or ())
        rows = list(reader)
    field_set = set(columns)
    canonical_aliases = {
        "record_id": {"record_id", "event_id"},
        "schema_version": {"schema_version"},
        "source": {"source", "source_kind"},
        "event_type": {"event_type"},
        "market_ticker": {"market_ticker", "market_id", "ticker"},
        "source_event_ts": {"source_event_ts", "event_ts", "timestamp"},
        "arrival_ts": {"arrival_ts", "received_at", "ingested_at"},
        "ingested_at": {"ingested_at"},
        "source_sequence": {"source_sequence", "sequence"},
        "payload_sha256": {"payload_sha256", "raw_payload_sha256"},
        "raw_payload_ref": {"raw_payload_ref", "source_file"},
    }
    missing = tuple(
        name for name, aliases in canonical_aliases.items() if not (field_set & aliases)
    )
    resolution_fields = {"resolved_label", "resolution_label", "raw_result"}
    labels = sum(1 for row in rows if any(str(row.get(field, "")).strip() for field in resolution_fields))
    source_ts = sum(1 for row in rows if any(str(row.get(field, "")).strip() for field in {"source_event_ts", "event_ts", "timestamp"}))
    arrivals = sum(1 for row in rows if any(str(row.get(field, "")).strip() for field in {"arrival_ts", "received_at", "ingested_at"}))
    quote_fields = {"yes_bid", "yes_bid_dollars", "yes_ask", "yes_ask_dollars", "no_bid", "no_bid_dollars", "no_ask", "no_ask_dollars"}
    quotes = sum(1 for row in rows if any(str(row.get(field, "")).strip() for field in quote_fields))
    # A CSV cannot establish component-level lineage unless it explicitly has a
    # named artifact or manifest.  The legacy file audited here has neither.
    missing_components = tuple(required_components)
    return CandidateAudit(
        path=path.as_posix(),
        sha256=sha256_file(path),
        rows=len(rows),
        columns=columns,
        missing_canonical_fields=missing,
        required_cohort_components_missing=missing_components,
        resolution_labels_present=labels,
        source_event_timestamp_present=source_ts,
        arrival_timestamp_present=arrivals,
        executable_quote_fields_present=quotes,
    )


def legacy_candidate_report(path: Path) -> dict[str, Any]:
    audit = audit_legacy_csv(path)
    hard_failures: list[str] = []
    if audit.missing_canonical_fields:
        hard_failures.append("missing_canonical_event_fields")
    if audit.arrival_timestamp_present != audit.rows:
        hard_failures.append("missing_arrival_timestamps")
    if audit.executable_quote_fields_present != audit.rows:
        hard_failures.append("missing_executable_quotes")
    if audit.required_cohort_components_missing:
        hard_failures.append("missing_required_cohort_artifacts")
    return {
        "artifact_type": "A1_LEGACY_CANDIDATE_QUALITY_AUDIT",
        "schema_version": EVENT_SCHEMA_VERSION,
        "candidate": audit.as_dict(),
        "eligibility": "ELIGIBLE" if audit.eligible else "NOT_ELIGIBLE",
        "hard_failures": hard_failures,
        "conclusion": (
            "This legacy posterior/resolution file is preserved as historical context only and is not an eligible research cohort."
            if not audit.eligible
            else "Candidate satisfies structural checks; an independent data-quality review is still required."
        ),
        "next_required_artifacts": list(REQUIRED_COHORT_COMPONENTS),
    }


def write_json(path: Path, payload: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
