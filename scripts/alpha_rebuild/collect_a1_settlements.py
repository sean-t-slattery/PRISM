#!/usr/bin/env python3
"""Append public, provenance-backed settlement labels to an A1 candidate.

The capture partition is never changed.  Each invocation creates a new,
write-once settlement partition holding the exact public market responses and
an append-only linkage record.  A non-settled response is retained as evidence
of unavailability rather than converted into a label.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Mapping


REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.prism_director.alpha_rebuild.a1_capture import (
    PUBLIC_PRODUCTION_BASE,
    audit_partition_records,
    load_jsonl,
    sha256_file,
    validate_partition_manifest,
)
from src.prism_kalshi_live.connectors.kalshi_rest import KalshiRestClient


SETTLEMENT_APPEND_SCHEMA_VERSION = "prism.a1.settlement_append_manifest.v1"
HTTP_STATUS = re.compile(r"HTTP error\s+(\d+)")


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def safe_name(value: str) -> str:
    return re.sub(r"[^A-Za-z0-9_.-]+", "_", value)


def write_exclusive(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
    with os.fdopen(descriptor, "wb") as handle:
        handle.write(data)


def write_json_exclusive(path: Path, payload: Any) -> None:
    write_exclusive(path, json.dumps(payload, indent=2, sort_keys=True).encode("utf-8") + b"\n")


def read_json_object(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path} is not a JSON object")
    return value


def safe_repo_path(path_value: object, *, field: str) -> Path:
    if not isinstance(path_value, str) or not path_value:
        raise ValueError(f"candidate pointer has no {field}")
    relative = Path(path_value)
    if relative.is_absolute() or ".." in relative.parts:
        raise ValueError(f"candidate pointer has unsafe {field}")
    return REPO_ROOT / relative


def load_and_validate_candidate(pointer_path: Path) -> tuple[dict[str, Any], Path, dict[str, Any]]:
    pointer = read_json_object(pointer_path)
    if pointer.get("artifact_type") != "A1_CANDIDATE_CAPTURE_POINTER":
        raise ValueError("candidate pointer has wrong artifact_type")
    manifest_path = safe_repo_path(pointer.get("manifest"), field="manifest")
    if not manifest_path.is_file():
        raise ValueError("candidate manifest is missing")
    expected_manifest_hash = pointer.get("manifest_sha256")
    if not isinstance(expected_manifest_hash, str) or sha256_file(manifest_path) != expected_manifest_hash:
        raise ValueError("candidate manifest hash does not match pointer")
    validation = validate_partition_manifest(manifest_path, repo_root=REPO_ROOT)
    if validation.get("status") != "PASS":
        raise ValueError("candidate partition does not pass offline validation")
    manifest = read_json_object(manifest_path)
    tickers = manifest.get("selected_market_tickers")
    if not isinstance(tickers, list) or not tickers or any(not isinstance(item, str) or not item for item in tickers):
        raise ValueError("candidate manifest has invalid selected_market_tickers")
    if pointer.get("partition") != manifest_path.parent.relative_to(REPO_ROOT).as_posix():
        raise ValueError("candidate pointer partition does not match manifest location")
    return pointer, manifest_path, manifest


def resolution_from_market(
    *,
    ticker: str,
    event_ticker: str,
    candidate_partition: str,
    candidate_manifest_sha256: str,
    market: Mapping[str, Any] | None,
    raw_entry: Mapping[str, Any],
) -> dict[str, Any]:
    status = str(market.get("status") or "") if market is not None else None
    result = str(market.get("result") or "").lower() if market is not None else ""
    settlement_ts = market.get("settlement_ts") if market is not None else None
    has_source_timestamp = isinstance(settlement_ts, str) and bool(settlement_ts)
    outcome_label = 1 if status == "settled" and result == "yes" else 0 if status == "settled" and result == "no" else None
    # A result without the venue's settlement timestamp is not a complete A1
    # label.  Keep the raw response, but do not let it satisfy the frozen
    # source-and-timestamp acceptance rule.
    label = outcome_label if outcome_label is not None and has_source_timestamp else None
    if raw_entry.get("status") != "PASS":
        reason = "SETTLEMENT_REQUEST_FAILED"
    elif outcome_label is None:
        reason = "MARKET_NOT_SETTLED_OR_RESULT_UNAVAILABLE"
    elif not has_source_timestamp:
        reason = "SETTLEMENT_TIMESTAMP_UNAVAILABLE"
    else:
        reason = None
    return {
        "market_ticker": ticker,
        "event_ticker": event_ticker,
        "candidate_capture_partition": candidate_partition,
        "candidate_manifest_sha256": candidate_manifest_sha256,
        "market_status_at_label_check": status,
        "market_result_at_label_check": result or None,
        "resolution_label": label,
        "resolution_source": "kalshi_public_trade_api_v2_market_by_ticker" if label is not None else None,
        "resolution_ts": settlement_ts if label is not None else None,
        "label_observed_at": raw_entry["arrival_ts"],
        "label_frozen_at": raw_entry["ingested_at"] if label is not None else None,
        "label_freeze_rule": "AVAILABLE_ONLY_AFTER_FIRST_CAPTURED_SETTLED_PAYLOAD",
        "raw_payload_ref": raw_entry["raw_payload_ref"],
        "payload_sha256": raw_entry["payload_sha256"],
        "exclusion_or_ambiguity_reason": reason,
    }


def labels_are_complete(labels: list[Mapping[str, Any]], *, expected_tickers: list[str]) -> bool:
    """Return true only for one complete, source-and-timestamp-backed label per market."""

    by_ticker = {str(item.get("market_ticker") or ""): item for item in labels}
    if set(by_ticker) != set(expected_tickers) or len(by_ticker) != len(labels):
        return False
    return all(
        item.get("resolution_label") in {0, 1}
        and isinstance(item.get("resolution_source"), str)
        and bool(item.get("resolution_source"))
        and isinstance(item.get("resolution_ts"), str)
        and bool(item.get("resolution_ts"))
        for item in labels
    )


def build_combined_cohort(
    *,
    pointer_path: Path,
    pointer: Mapping[str, Any],
    candidate_manifest_path: Path,
    candidate_manifest: Mapping[str, Any],
    settlement_manifest_path: Path,
    settlement_manifest: Mapping[str, Any],
    labels: list[Mapping[str, Any]],
    out_root: Path,
) -> dict[str, Any]:
    """Freeze a linked, labelled A1 cohort without touching either input partition."""

    expected_tickers = [str(item) for item in candidate_manifest["selected_market_tickers"]]
    if not labels_are_complete(labels, expected_tickers=expected_tickers):
        raise ValueError("cannot freeze a combined cohort without complete provenance-backed labels")
    candidate_validation = validate_partition_manifest(candidate_manifest_path, repo_root=REPO_ROOT)
    if candidate_validation.get("status") != "PASS":
        raise ValueError("candidate partition validation failed before combined-cohort freeze")
    collection_started_at = str(candidate_manifest["collection_started_at"])
    collection_completed_at = str(candidate_manifest["collection_completed_at"])
    records = load_jsonl(candidate_manifest_path.parent / "MARKET_EVENT_LEDGER.jsonl")
    quotes = load_jsonl(candidate_manifest_path.parent / "EXECUTABLE_QUOTE_LEDGER.jsonl")
    request_log = candidate_manifest.get("request_log")
    if not isinstance(request_log, list):
        raise ValueError("candidate manifest request_log is invalid")
    # The capture spec, not an inferred manifest field, is the acceptance
    # authority. Reload it after the original partition validator has already
    # confirmed its hash and lineage.
    spec_path = safe_repo_path(candidate_manifest.get("spec_ref"), field="spec_ref")
    spec = read_json_object(spec_path)
    quality = audit_partition_records(
        records=records,
        quotes=quotes,
        raw_entries=[item for item in request_log if isinstance(item, Mapping)],
        repo_root=REPO_ROOT,
        expected_snapshots=int(spec["collection"]["snapshot_count"]),
        expected_markets=expected_tickers,
        request_failures=sum(item.get("status") != "PASS" for item in request_log if isinstance(item, Mapping)),
        collection_started_at=collection_started_at,
        collection_completed_at=collection_completed_at,
        resolutions=labels,
        seed_acceptance=spec["seed_acceptance"],
        exit_acceptance=spec["a1_exit_acceptance"],
    )
    if quality.get("seed_gate") != "PASS" or quality.get("a1_exit_gate") != "PASS_PENDING_INDEPENDENT_REVIEW":
        raise ValueError("combined cohort did not meet the expected pending-independent-review quality state")
    completed_at = utc_now()
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ") + "-" + uuid.uuid4().hex[:8]
    partition = out_root / "source=kalshi_public" / f"date={completed_at[:10]}" / f"partition={run_id}"
    partition.mkdir(parents=True, exist_ok=False)
    quality_path = partition / "DATA_QUALITY_REPORT.json"
    write_json_exclusive(quality_path, quality)
    manifest_payload = {
        "artifact_type": "A1_COMBINED_COHORT_MANIFEST",
        "schema_version": "prism.a1.combined_cohort_manifest.v1",
        "cohort_id": run_id,
        "frozen_at": completed_at,
        "candidate_pointer_ref": pointer_path.relative_to(REPO_ROOT).as_posix(),
        "candidate_pointer_sha256": sha256_file(pointer_path),
        "candidate_manifest_ref": candidate_manifest_path.relative_to(REPO_ROOT).as_posix(),
        "candidate_manifest_sha256": pointer["manifest_sha256"],
        "settlement_append_manifest_ref": settlement_manifest_path.relative_to(REPO_ROOT).as_posix(),
        "settlement_append_manifest_sha256": sha256_file(settlement_manifest_path),
        "input_partition_policy": "INPUT_PARTITIONS_ARE_IMMUTABLE_AND_REFERENCED_BY_HASH",
        "selected_event_ticker": candidate_manifest["selected_event_ticker"],
        "selected_market_tickers": expected_tickers,
        "resolution_linkage": [dict(item) for item in labels],
        "quality_report_ref": quality_path.relative_to(REPO_ROOT).as_posix(),
        "quality_report_sha256": sha256_file(quality_path),
        "quality": quality,
        "input_validations": {
            "candidate_partition": "PASS",
            "settlement_append_methods": sorted({str(item.get("method")) for item in settlement_manifest["request_log"]}),
            "settlement_append_credentials_used": settlement_manifest["credentials_used"],
            "settlement_append_order_mutation_calls": settlement_manifest["order_mutation_calls"],
        },
        "promotion_effect": "A1 is eligible only for a fresh independent review; this combined manifest does not self-certify A1 exit, A2, economic viability, or trading.",
    }
    manifest_path = partition / "COMBINED_A1_MANIFEST.json"
    write_json_exclusive(manifest_path, manifest_payload)
    return {
        "partition": partition.relative_to(REPO_ROOT).as_posix(),
        "manifest": manifest_path.relative_to(REPO_ROOT).as_posix(),
        "manifest_sha256": sha256_file(manifest_path),
        "quality_report": quality_path.relative_to(REPO_ROOT).as_posix(),
        "a1_exit_gate": quality["a1_exit_gate"],
    }


class RawSettlementWriter:
    def __init__(self, partition: Path) -> None:
        self.partition = partition
        self.raw_dir = partition / "raw"
        self.raw_dir.mkdir(parents=True, exist_ok=False)
        self.entries: list[dict[str, Any]] = []

    def capture(
        self, ticker: str, call: Callable[[], Mapping[str, Any]]
    ) -> tuple[Mapping[str, Any] | None, dict[str, Any]]:
        request_started_at = utc_now()
        started = time.monotonic()
        error: dict[str, Any] | None = None
        try:
            payload = call()
            if not isinstance(payload, Mapping):
                raise TypeError("response must be a JSON object")
            status = "PASS"
        except Exception as exc:
            match = HTTP_STATUS.search(str(exc))
            payload = {
                "error_type": type(exc).__name__,
                "http_status": int(match.group(1)) if match else None,
                "detail_redacted": True,
            }
            status = "FAIL"
            error = dict(payload)
        arrival_ts = utc_now()
        sequence = len(self.entries) + 1
        path = self.raw_dir / f"{sequence:04d}_market_{safe_name(ticker)}.json"
        write_json_exclusive(path, payload)
        ingested_at = utc_now()
        entry = {
            "capture_id": f"market:{ticker}",
            "market_ticker": ticker,
            "method": "GET",
            "endpoint": f"/markets/{ticker}",
            "request_started_at": request_started_at,
            "arrival_ts": arrival_ts,
            "ingested_at": ingested_at,
            "elapsed_ms": round((time.monotonic() - started) * 1000, 3),
            "status": status,
            "raw_payload_ref": path.relative_to(REPO_ROOT).as_posix(),
            "payload_sha256": sha256_file(path),
            "payload_bytes": path.stat().st_size,
        }
        if error:
            entry["error"] = error
        self.entries.append(entry)
        return (payload if status == "PASS" else None), entry


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--acknowledge-public-read-only", action="store_true")
    parser.add_argument(
        "--candidate-pointer",
        type=Path,
        default=Path("docs/project-plan/alpha-rebuild/A1_CANDIDATE_CAPTURE.json"),
    )
    parser.add_argument("--out-root", type=Path, default=Path("data/alpha_rebuild/a1_settlement"))
    parser.add_argument("--combined-out-root", type=Path, default=Path("data/alpha_rebuild/a1_combined"))
    args = parser.parse_args()
    if not args.acknowledge_public_read_only:
        raise SystemExit("Refusing network access without --acknowledge-public-read-only")

    pointer_path = args.candidate_pointer if args.candidate_pointer.is_absolute() else REPO_ROOT / args.candidate_pointer
    pointer, manifest_path, manifest = load_and_validate_candidate(pointer_path)
    root = args.out_root if args.out_root.is_absolute() else REPO_ROOT / args.out_root
    allowed_root = (REPO_ROOT / "data" / "alpha_rebuild" / "a1_settlement").resolve()
    if root.resolve() != allowed_root:
        raise SystemExit("--out-root must be data/alpha_rebuild/a1_settlement")
    combined_root = args.combined_out_root if args.combined_out_root.is_absolute() else REPO_ROOT / args.combined_out_root
    allowed_combined_root = (REPO_ROOT / "data" / "alpha_rebuild" / "a1_combined").resolve()
    if combined_root.resolve() != allowed_combined_root:
        raise SystemExit("--combined-out-root must be data/alpha_rebuild/a1_combined")

    started_at = utc_now()
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ") + "-" + uuid.uuid4().hex[:8]
    partition = root / "source=kalshi_public" / f"date={started_at[:10]}" / f"partition={run_id}"
    partition.mkdir(parents=True, exist_ok=False)
    writer = RawSettlementWriter(partition)
    client = KalshiRestClient(base_url=PUBLIC_PRODUCTION_BASE, use_auth=False, timeout_s=15.0, max_retries=1)
    event_ticker = str(manifest.get("selected_event_ticker") or "")
    candidate_partition = manifest_path.parent.relative_to(REPO_ROOT).as_posix()
    labels: list[dict[str, Any]] = []
    for ticker_value in manifest["selected_market_tickers"]:
        ticker = str(ticker_value)
        market, raw_entry = writer.capture(ticker, lambda ticker=ticker: client.get_market(ticker))
        labels.append(
            resolution_from_market(
                ticker=ticker,
                event_ticker=event_ticker,
                candidate_partition=candidate_partition,
                candidate_manifest_sha256=str(pointer["manifest_sha256"]),
                market=market,
                raw_entry=raw_entry,
            )
        )
    completed_at = utc_now()
    linkage_path = partition / "RESOLUTION_LINKAGE_APPEND.json"
    write_json_exclusive(linkage_path, labels)
    manifest_payload = {
        "artifact_type": "A1_SETTLEMENT_APPEND_MANIFEST",
        "schema_version": SETTLEMENT_APPEND_SCHEMA_VERSION,
        "append_id": run_id,
        "created_at": completed_at,
        "candidate_pointer_ref": pointer_path.relative_to(REPO_ROOT).as_posix(),
        "candidate_pointer_sha256": sha256_file(pointer_path),
        "candidate_capture_partition": candidate_partition,
        "candidate_manifest_ref": manifest_path.relative_to(REPO_ROOT).as_posix(),
        "candidate_manifest_sha256": pointer["manifest_sha256"],
        "source": {
            "base_url": PUBLIC_PRODUCTION_BASE,
            "authentication": "DISABLED_PUBLIC_ENDPOINTS_ONLY",
            "rest_method_allowlist": ["GET"],
        },
        "collection_started_at": started_at,
        "collection_completed_at": completed_at,
        "raw_revision_policy": "WRITE_ONCE_NEW_PARTITION_PER_RUN",
        "request_log": writer.entries,
        "artifacts": [
            {
                "path": path.relative_to(REPO_ROOT).as_posix(),
                "sha256": sha256_file(path),
                "bytes": path.stat().st_size,
            }
            for path in [linkage_path, *sorted(writer.raw_dir.glob("*.json"))]
        ],
        "label_summary": {
            "markets_requested": len(labels),
            "labels_resolved": sum(item["resolution_label"] in {0, 1} for item in labels),
            "labels_unavailable": sum(item["resolution_label"] is None for item in labels),
            "request_failures": sum(item["status"] != "PASS" for item in writer.entries),
        },
        "credentials_used": False,
        "order_mutation_calls": 0,
        "promotion_effect": "Settlement labels may be used only after an independent reviewer verifies this append artifact; this collector does not self-certify A1 exit or any later epoch.",
    }
    append_manifest_path = partition / "SETTLEMENT_APPEND_MANIFEST.json"
    write_json_exclusive(append_manifest_path, manifest_payload)
    summary = {
        "partition": partition.relative_to(REPO_ROOT).as_posix(),
        "manifest": append_manifest_path.relative_to(REPO_ROOT).as_posix(),
        "manifest_sha256": sha256_file(append_manifest_path),
        **manifest_payload["label_summary"],
        "credentials_used": False,
        "order_mutation_calls": 0,
    }
    if labels_are_complete(labels, expected_tickers=[str(item) for item in manifest["selected_market_tickers"]]):
        summary["combined_cohort"] = build_combined_cohort(
            pointer_path=pointer_path,
            pointer=pointer,
            candidate_manifest_path=manifest_path,
            candidate_manifest=manifest,
            settlement_manifest_path=append_manifest_path,
            settlement_manifest=manifest_payload,
            labels=labels,
            out_root=combined_root,
        )
    print(json.dumps(summary, indent=2, sort_keys=True))
    if summary["labels_resolved"] != summary["markets_requested"]:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
