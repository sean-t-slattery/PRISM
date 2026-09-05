#!/usr/bin/env python3
"""Capture one immutable public Kalshi A1 point-in-time seed partition."""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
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
    A1_MANIFEST_VERSION,
    PUBLIC_PRODUCTION_BASE,
    audit_partition_records,
    canonical_json_bytes,
    executable_quote,
    parse_timestamp,
    select_event_markets,
    sha256_bytes,
    sha256_file,
    validate_capture_spec,
)
from src.prism_director.alpha_rebuild.point_in_time import EVENT_SCHEMA_VERSION
from src.prism_kalshi_live.connectors.kalshi_rest import KalshiRestClient


HTTP_STATUS = re.compile(r"HTTP error\s+(\d+)")


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def git_head() -> str:
    return subprocess.check_output(
        ["git", "-C", str(REPO_ROOT), "rev-parse", "HEAD"], text=True, stderr=subprocess.DEVNULL
    ).strip()


def git_status_porcelain() -> list[str]:
    output = subprocess.check_output(
        ["git", "-C", str(REPO_ROOT), "status", "--porcelain=v1", "--untracked-files=all"],
        text=True,
        stderr=subprocess.DEVNULL,
    )
    return [line for line in output.splitlines() if line]


def source_file_manifest(paths: list[str]) -> list[dict[str, Any]]:
    return [
        {
            "path": path,
            "sha256": sha256_file(REPO_ROOT / path),
            "bytes": (REPO_ROOT / path).stat().st_size,
        }
        for path in paths
    ]


def safe_name(value: str) -> str:
    return re.sub(r"[^A-Za-z0-9_.-]+", "_", value)


def write_exclusive(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
    with os.fdopen(descriptor, "wb") as handle:
        handle.write(data)


def write_json_exclusive(path: Path, payload: Any) -> None:
    write_exclusive(path, json.dumps(payload, indent=2, sort_keys=True).encode("utf-8") + b"\n")


def write_jsonl_exclusive(path: Path, records: list[Mapping[str, Any]]) -> None:
    encoded = b"".join(canonical_json_bytes(record) + b"\n" for record in records)
    write_exclusive(path, encoded)


class RawWriter:
    def __init__(self, partition: Path) -> None:
        self.partition = partition
        self.raw_dir = partition / "raw"
        self.raw_dir.mkdir(parents=True, exist_ok=False)
        self.entries: list[dict[str, Any]] = []

    def capture(self, label: str, call: Callable[[], Mapping[str, Any]]) -> tuple[Mapping[str, Any] | None, dict[str, Any]]:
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
        path = self.raw_dir / f"{sequence:04d}_{safe_name(label)}.json"
        write_json_exclusive(path, payload)
        ingested_at = utc_now()
        relative = path.relative_to(REPO_ROOT).as_posix()
        entry = {
            "capture_id": label,
            "method": "GET",
            "request_started_at": request_started_at,
            "arrival_ts": arrival_ts,
            "ingested_at": ingested_at,
            "elapsed_ms": round((time.monotonic() - started) * 1000, 3),
            "status": status,
            "raw_payload_ref": relative,
            "payload_sha256": sha256_file(path),
            "payload_bytes": path.stat().st_size,
        }
        if error:
            entry["error"] = error
        self.entries.append(entry)
        return (payload if status == "PASS" else None), entry


def event_record(
    *,
    record_id: str,
    event_type: str,
    market_ticker: str,
    source_event_ts: str,
    source_sequence: str,
    raw_entry: Mapping[str, Any],
    event_payload: Mapping[str, Any],
) -> dict[str, Any]:
    return {
        "record_id": record_id,
        "schema_version": EVENT_SCHEMA_VERSION,
        "source": "kalshi_public_trade_api_v2",
        "event_type": event_type,
        "market_ticker": market_ticker,
        "source_event_ts": source_event_ts,
        "arrival_ts": raw_entry["arrival_ts"],
        "ingested_at": raw_entry["ingested_at"],
        "source_sequence": source_sequence,
        "payload_sha256": raw_entry["payload_sha256"],
        "raw_payload_ref": raw_entry["raw_payload_ref"],
        "event_payload": dict(event_payload),
    }


def source_time_or_arrival(value: Any, arrival_ts: str) -> tuple[str, str]:
    try:
        parsed = parse_timestamp(value)
        if parsed <= parse_timestamp(arrival_ts):
            return str(value), "VENUE_TIMESTAMP"
    except ValueError:
        pass
    return arrival_ts, "CLIENT_RECEIPT_SURROGATE_NO_VENUE_SNAPSHOT_TIMESTAMP"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--acknowledge-public-read-only", action="store_true")
    parser.add_argument(
        "--spec",
        type=Path,
        default=Path("docs/project-plan/alpha-rebuild/A1_CAPTURE_SPEC.json"),
    )
    parser.add_argument("--out-root", type=Path, default=Path("data/alpha_rebuild/a1"))
    args = parser.parse_args()
    if not args.acknowledge_public_read_only:
        raise SystemExit("Refusing network access without --acknowledge-public-read-only")

    spec_path = args.spec if args.spec.is_absolute() else REPO_ROOT / args.spec
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    errors = validate_capture_spec(spec)
    if errors:
        raise SystemExit("Invalid A1 capture spec: " + ", ".join(errors))
    source_tree_changes = git_status_porcelain()
    lineage = spec.get("lineage")
    required_source_files = list(lineage.get("required_source_files", [])) if isinstance(lineage, Mapping) else []
    if isinstance(lineage, Mapping) and lineage.get("require_clean_source_tree_at_start") is True:
        if source_tree_changes:
            raise SystemExit(
                "Refusing A1 capture because the source tree is not clean at start; "
                "commit or remove all changes first"
            )
    source_files = source_file_manifest(required_source_files)
    code_revision = git_head()
    root = args.out_root if args.out_root.is_absolute() else REPO_ROOT / args.out_root
    allowed_root = (REPO_ROOT / "data" / "alpha_rebuild" / "a1").resolve()
    if root.resolve() != allowed_root:
        raise SystemExit("--out-root must be data/alpha_rebuild/a1")

    collection_started_at = utc_now()
    date_part = collection_started_at[:10]
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ") + "-" + uuid.uuid4().hex[:8]
    partition = root / "source=kalshi_public" / f"date={date_part}" / f"partition={run_id}"
    partition.mkdir(parents=True, exist_ok=False)
    writer = RawWriter(partition)
    client = KalshiRestClient(
        base_url=PUBLIC_PRODUCTION_BASE,
        use_auth=False,
        timeout_s=15.0,
        max_retries=1,
    )

    selection = spec["selection"]
    discovery, discovery_entry = writer.capture(
        "discovery_markets",
        lambda: client.list_markets(
            {
                "series_ticker": selection["series_ticker"],
                "status": selection["status"],
                "mve_filter": selection["mve_filter"],
                "limit": 1000,
            }
        ),
    )
    if discovery is None:
        raise SystemExit("A1 discovery request failed; partial immutable partition retained")
    try:
        selected = select_event_markets(
            [item for item in discovery.get("markets", []) if isinstance(item, Mapping)],
            collection_start=collection_started_at,
            selection=selection,
        )
    except ValueError as exc:
        failure = {
            "artifact_type": "A1_CAPTURE_FAILURE",
            "schema_version": A1_MANIFEST_VERSION,
            "cohort_id": run_id,
            "spec_id": spec["spec_id"],
            "recorded_at": utc_now(),
            "failure_type": "SELECTION_RULE_NO_MATCH",
            "detail": str(exc),
            "raw_artifacts": writer.entries,
            "credentials_used": False,
            "order_mutation_calls": 0,
        }
        write_json_exclusive(partition / "CAPTURE_FAILURE.json", failure)
        print(json.dumps(failure, indent=2, sort_keys=True))
        raise SystemExit(2) from exc
    selected_event = str(selected[0]["event_ticker"])
    selected_tickers = [str(market["ticker"]) for market in selected]

    records: list[dict[str, Any]] = []
    quotes: list[dict[str, Any]] = []
    seen_trade_ids: set[str] = set()
    latest_markets: dict[str, Mapping[str, Any]] = {str(item["ticker"]): item for item in selected}
    snapshots = int(spec["collection"]["snapshot_count"])
    interval = float(spec["collection"]["interval_seconds"])
    trade_limit = int(spec["collection"]["trade_limit_per_market_per_snapshot"])
    request_failures = 0

    for snapshot_index in range(snapshots):
        if snapshot_index:
            time.sleep(interval)
        market_payload, market_entry = writer.capture(
            f"snapshot_{snapshot_index:03d}_markets",
            lambda: client.list_markets(
                {
                    "event_ticker": selected_event,
                    "mve_filter": "exclude",
                    "limit": 1000,
                }
            ),
        )
        if market_payload is None:
            request_failures += 1
            current_markets: dict[str, Mapping[str, Any]] = {}
        else:
            current_markets = {
                str(item["ticker"]): item
                for item in market_payload.get("markets", [])
                if isinstance(item, Mapping) and item.get("ticker") in selected_tickers
            }
            latest_markets.update(current_markets)
        for ticker in selected_tickers:
            market = current_markets.get(ticker)
            if market is None:
                gap_payload = {
                    "gap_kind": "missing_market_snapshot",
                    "snapshot_index": snapshot_index,
                    "source_timestamp_semantics": "CLIENT_RECEIPT_TIME",
                }
                records.append(
                    event_record(
                        record_id=f"{run_id}:gap:market:{snapshot_index}:{ticker}",
                        event_type="gap",
                        market_ticker=ticker,
                        source_event_ts=market_entry["arrival_ts"],
                        source_sequence=f"rest:{snapshot_index}:missing_market",
                        raw_entry=market_entry,
                        event_payload=gap_payload,
                    )
                )
            else:
                quote = executable_quote(market)
                quote_id = f"{run_id}:quote:{snapshot_index}:{ticker}"
                quote_record = {
                    "quote_id": quote_id,
                    "market_ticker": ticker,
                    "event_ticker": selected_event,
                    "snapshot_index": snapshot_index,
                    "observed_at": market_entry["arrival_ts"],
                    "ingested_at": market_entry["ingested_at"],
                    "raw_payload_ref": market_entry["raw_payload_ref"],
                    "payload_sha256": market_entry["payload_sha256"],
                    **quote,
                }
                quotes.append(quote_record)
                records.append(
                    event_record(
                        record_id=quote_id,
                        event_type="quote",
                        market_ticker=ticker,
                        source_event_ts=market_entry["arrival_ts"],
                        source_sequence=f"rest:{snapshot_index}:quote",
                        raw_entry=market_entry,
                        event_payload={
                            **quote,
                            "event_ticker": selected_event,
                            "snapshot_index": snapshot_index,
                            "source_timestamp_semantics": "CLIENT_RECEIPT_SURROGATE_NO_VENUE_SNAPSHOT_TIMESTAMP",
                        },
                    )
                )
                if snapshot_index == 0:
                    lifecycle_ts, semantics = source_time_or_arrival(
                        market.get("updated_time"), market_entry["arrival_ts"]
                    )
                    records.append(
                        event_record(
                            record_id=f"{run_id}:market_lifecycle:{ticker}",
                            event_type="market_lifecycle",
                            market_ticker=ticker,
                            source_event_ts=lifecycle_ts,
                            source_sequence=f"market_updated:{market.get('updated_time') or 'missing'}",
                            raw_entry=market_entry,
                            event_payload={
                                "event_ticker": selected_event,
                                "status": market.get("status"),
                                "open_time": market.get("open_time"),
                                "close_time": market.get("close_time"),
                                "expiration_time": market.get("expiration_time"),
                                "source_timestamp_semantics": semantics,
                            },
                        )
                    )

            orderbook, orderbook_entry = writer.capture(
                f"snapshot_{snapshot_index:03d}_{ticker}_orderbook",
                lambda ticker=ticker: client.get_orderbook(market_id=ticker),
            )
            if orderbook is None:
                request_failures += 1
                orderbook_event_type = "gap"
                orderbook_payload = {
                    "gap_kind": "orderbook_request_failed",
                    "snapshot_index": snapshot_index,
                    "source_timestamp_semantics": "CLIENT_RECEIPT_TIME",
                }
            else:
                orderbook_event_type = "book"
                orderbook_payload = {
                    "snapshot_index": snapshot_index,
                    "orderbook_fp": orderbook.get("orderbook_fp"),
                    "source_timestamp_semantics": "CLIENT_RECEIPT_SURROGATE_NO_VENUE_SNAPSHOT_TIMESTAMP",
                }
            records.append(
                event_record(
                    record_id=f"{run_id}:{orderbook_event_type}:book:{snapshot_index}:{ticker}",
                    event_type=orderbook_event_type,
                    market_ticker=ticker,
                    source_event_ts=orderbook_entry["arrival_ts"],
                    source_sequence=f"rest:{snapshot_index}:orderbook",
                    raw_entry=orderbook_entry,
                    event_payload=orderbook_payload,
                )
            )

            trades, trades_entry = writer.capture(
                f"snapshot_{snapshot_index:03d}_{ticker}_trades",
                lambda ticker=ticker: client.get_trades(market_id=ticker, limit=trade_limit),
            )
            if trades is None:
                request_failures += 1
                records.append(
                    event_record(
                        record_id=f"{run_id}:gap:trades:{snapshot_index}:{ticker}",
                        event_type="gap",
                        market_ticker=ticker,
                        source_event_ts=trades_entry["arrival_ts"],
                        source_sequence=f"rest:{snapshot_index}:trades_failed",
                        raw_entry=trades_entry,
                        event_payload={
                            "gap_kind": "trades_request_failed",
                            "snapshot_index": snapshot_index,
                            "source_timestamp_semantics": "CLIENT_RECEIPT_TIME",
                        },
                    )
                )
                continue
            for trade in trades.get("trades", []):
                if not isinstance(trade, Mapping):
                    continue
                trade_id = str(trade.get("trade_id") or "")
                trade_ticker = str(trade.get("ticker") or trade.get("market_ticker") or ticker)
                if not trade_id or trade_id in seen_trade_ids or trade_ticker not in selected_tickers:
                    continue
                seen_trade_ids.add(trade_id)
                trade_ts, semantics = source_time_or_arrival(
                    trade.get("created_time"), trades_entry["arrival_ts"]
                )
                records.append(
                    event_record(
                        record_id=f"kalshi:trade:{trade_id}",
                        event_type="trade",
                        market_ticker=trade_ticker,
                        source_event_ts=trade_ts,
                        source_sequence=trade_id,
                        raw_entry=trades_entry,
                        event_payload={
                            "trade_id": trade_id,
                            "count_fp": trade.get("count_fp"),
                            "yes_price_dollars": trade.get("yes_price_dollars"),
                            "no_price_dollars": trade.get("no_price_dollars"),
                            "taker_outcome_side": trade.get("taker_outcome_side"),
                            "taker_book_side": trade.get("taker_book_side"),
                            "source_timestamp_semantics": semantics,
                        },
                    )
                )

    collection_completed_at = utc_now()
    resolutions: list[dict[str, Any]] = []
    for ticker in selected_tickers:
        market = latest_markets[ticker]
        result = str(market.get("result") or "").lower()
        status = str(market.get("status") or "")
        label = 1 if status == "settled" and result == "yes" else 0 if status == "settled" and result == "no" else None
        resolutions.append(
            {
                "market_ticker": ticker,
                "event_ticker": selected_event,
                "status_at_capture_end": status,
                "resolution_label": label,
                "resolution_source": "kalshi_public_market_payload" if label is not None else None,
                "resolution_ts": market.get("settlement_ts") if label is not None else None,
                "label_freeze_rule": "AVAILABLE_ONLY_AFTER_FIRST_CAPTURED_SETTLED_PAYLOAD",
                "exclusion_or_ambiguity_reason": None if label is not None else "MARKET_NOT_SETTLED_AT_CAPTURE_END",
            }
        )

    quality = audit_partition_records(
        records=records,
        quotes=quotes,
        raw_entries=writer.entries,
        repo_root=REPO_ROOT,
        expected_snapshots=snapshots,
        expected_markets=selected_tickers,
        request_failures=request_failures,
        collection_started_at=collection_started_at,
        collection_completed_at=collection_completed_at,
        resolutions=resolutions,
        seed_acceptance=spec["seed_acceptance"],
        exit_acceptance=spec["a1_exit_acceptance"],
    )

    ledger_path = partition / "MARKET_EVENT_LEDGER.jsonl"
    quotes_path = partition / "EXECUTABLE_QUOTE_LEDGER.jsonl"
    resolution_path = partition / "RESOLUTION_LINKAGE.json"
    quality_path = partition / "DATA_QUALITY_REPORT.json"
    write_jsonl_exclusive(ledger_path, records)
    write_jsonl_exclusive(quotes_path, quotes)
    write_json_exclusive(resolution_path, resolutions)
    write_json_exclusive(quality_path, quality)
    artifacts = [ledger_path, quotes_path, resolution_path, quality_path, *sorted(writer.raw_dir.glob("*.json"))]
    manifest = {
        "artifact_type": "A1_DATASET_MANIFEST",
        "schema_version": A1_MANIFEST_VERSION,
        "cohort_id": run_id,
        "spec_id": spec["spec_id"],
        "spec_ref": spec_path.relative_to(REPO_ROOT).as_posix(),
        "spec_sha256": sha256_file(spec_path),
        "code_revision": code_revision,
        "source_tree_clean_at_start": not source_tree_changes,
        "source_files": source_files,
        "collection_started_at": collection_started_at,
        "collection_completed_at": collection_completed_at,
        "as_of_cutoff": collection_completed_at,
        "source": spec["source"],
        "source_entitlement": "PUBLIC_UNAUTHENTICATED_MARKET_DATA",
        "selected_event_ticker": selected_event,
        "selected_market_tickers": selected_tickers,
        "selection_rule": spec["selection"],
        "raw_revision_policy": spec["collection"]["raw_revision_policy"],
        "artifacts": [
            {
                "path": path.relative_to(REPO_ROOT).as_posix(),
                "sha256": sha256_file(path),
                "bytes": path.stat().st_size,
            }
            for path in artifacts
        ],
        "request_log": writer.entries,
        "seed_gate": quality["seed_gate"],
        "a1_exit_gate": quality["a1_exit_gate"],
        "limitations": quality["limitations"],
    }
    manifest_path = partition / "AS_OF_VIEW_MANIFEST.json"
    write_json_exclusive(manifest_path, manifest)
    summary = {
        "partition": partition.relative_to(REPO_ROOT).as_posix(),
        "manifest": manifest_path.relative_to(REPO_ROOT).as_posix(),
        "manifest_sha256": sha256_file(manifest_path),
        "selected_event_ticker": selected_event,
        "market_count": len(selected_tickers),
        "snapshot_count": snapshots,
        "canonical_record_count": len(records),
        "quote_record_count": len(quotes),
        "request_count": len(writer.entries),
        "request_failures": request_failures,
        "seed_gate": quality["seed_gate"],
        "a1_exit_gate": quality["a1_exit_gate"],
        "a1_exit_failures": quality["a1_exit_failures"],
        "order_mutation_calls": 0,
        "credentials_used": False,
    }
    print(json.dumps(summary, indent=2, sort_keys=True))
    if quality["seed_gate"] != "PASS":
        raise SystemExit(2)


if __name__ == "__main__":
    main()
