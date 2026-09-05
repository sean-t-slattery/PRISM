"""Pure selection and audit helpers for A1 public point-in-time captures."""

from __future__ import annotations

import hashlib
import json
import subprocess
from collections import defaultdict
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence

from src.prism_director.alpha_rebuild.point_in_time import validate_event_record


A1_CAPTURE_SPEC_VERSION = "prism.a1.capture_spec.v1"
A1_MANIFEST_VERSION = "prism.a1.dataset_manifest.v1"
PUBLIC_PRODUCTION_BASE = "https://external-api.kalshi.com/trade-api/v2"
QUOTE_FIELDS = (
    "yes_bid_dollars",
    "yes_ask_dollars",
    "no_bid_dollars",
    "no_ask_dollars",
)


def canonical_json_bytes(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=True, separators=(",", ":"), sort_keys=True).encode("utf-8")


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def parse_timestamp(value: Any) -> datetime:
    if not isinstance(value, str) or not value:
        raise ValueError("timestamp must be a non-empty RFC3339 string")
    parsed = datetime.fromisoformat(value[:-1] + "+00:00" if value.endswith("Z") else value)
    if parsed.tzinfo is None:
        raise ValueError("timestamp must include a timezone")
    return parsed


def decimal_or_none(value: Any) -> Decimal | None:
    try:
        parsed = Decimal(str(value))
    except (InvalidOperation, ValueError):
        return None
    return parsed if parsed.is_finite() else None


def validate_capture_spec(spec: Mapping[str, Any]) -> list[str]:
    errors: list[str] = []
    if spec.get("schema_version") != A1_CAPTURE_SPEC_VERSION:
        errors.append("unsupported_schema_version")
    source = spec.get("source")
    if not isinstance(source, Mapping):
        errors.append("missing_source")
    else:
        if source.get("base_url") != PUBLIC_PRODUCTION_BASE:
            errors.append("source_must_be_public_production")
        if source.get("authentication") != "DISABLED_PUBLIC_ENDPOINTS_ONLY":
            errors.append("authentication_must_be_disabled")
    selection = spec.get("selection")
    if not isinstance(selection, Mapping):
        errors.append("missing_selection")
    else:
        if not selection.get("series_ticker"):
            errors.append("missing_series_ticker")
        if selection.get("mve_filter") != "exclude":
            errors.append("mve_must_be_excluded")
        if selection.get("market_type") != "binary":
            errors.append("market_type_must_be_binary")
        accepted_statuses = selection.get("accepted_payload_statuses")
        if not isinstance(accepted_statuses, list) or set(accepted_statuses) != {"active", "open"}:
            errors.append("accepted_payload_statuses_must_cover_active_and_open")
        if selection.get("price_or_liquidity_used_for_selection") is not False:
            errors.append("selection_must_not_use_price_or_liquidity")
        minimum = selection.get("minimum_markets")
        maximum = selection.get("maximum_markets")
        if not isinstance(minimum, int) or not isinstance(maximum, int) or not 1 <= minimum <= maximum:
            errors.append("invalid_market_count_bounds")
    collection = spec.get("collection")
    if not isinstance(collection, Mapping):
        errors.append("missing_collection")
    else:
        if collection.get("rest_method_allowlist") != ["GET"]:
            errors.append("rest_allowlist_must_be_get_only")
        if not isinstance(collection.get("snapshot_count"), int) or collection.get("snapshot_count", 0) < 1:
            errors.append("invalid_snapshot_count")
        if not isinstance(collection.get("interval_seconds"), (int, float)) or collection.get("interval_seconds", -1) < 0:
            errors.append("invalid_interval_seconds")
        minimum_duration = collection.get("minimum_collection_duration_seconds")
        if minimum_duration is not None:
            if not isinstance(minimum_duration, (int, float)) or minimum_duration < 0:
                errors.append("invalid_minimum_collection_duration")
            elif (
                isinstance(collection.get("snapshot_count"), int)
                and isinstance(collection.get("interval_seconds"), (int, float))
                and (collection["snapshot_count"] - 1) * collection["interval_seconds"] < minimum_duration
            ):
                errors.append("snapshot_schedule_below_minimum_collection_duration")
        if collection.get("raw_revision_policy") != "WRITE_ONCE_NEW_PARTITION_PER_RUN":
            errors.append("raw_revision_policy_must_be_write_once")
    preregistration = spec.get("pre_registration")
    if not isinstance(preregistration, Mapping):
        errors.append("missing_pre_registration")
    else:
        for field in (
            "selection_frozen_before_canonical_capture",
            "no_model_or_feature_selection",
            "no_outcome_lookup_before_label_freeze",
        ):
            if preregistration.get(field) is not True:
                errors.append(f"pre_registration_required:{field}")
    lineage = spec.get("lineage")
    if lineage is not None:
        if not isinstance(lineage, Mapping):
            errors.append("invalid_lineage_policy")
        else:
            if lineage.get("require_clean_source_tree_at_start") is not True:
                errors.append("lineage_must_require_clean_source_tree")
            required_source_files = lineage.get("required_source_files")
            if (
                not isinstance(required_source_files, list)
                or not required_source_files
                or any(not isinstance(item, str) or not item for item in required_source_files)
                or len(required_source_files) != len(set(required_source_files))
            ):
                errors.append("invalid_required_source_files")
    return errors


def select_event_markets(
    markets: Iterable[Mapping[str, Any]],
    *,
    collection_start: str,
    selection: Mapping[str, Any],
) -> list[Mapping[str, Any]]:
    """Apply the frozen non-price selection rule and return one whole event."""

    started = parse_timestamp(collection_start)
    minimum_horizon = float(selection["minimum_seconds_to_close"])
    maximum_horizon = float(selection["maximum_seconds_to_close"])
    grouped: dict[str, list[Mapping[str, Any]]] = defaultdict(list)
    close_by_event: dict[str, datetime] = {}
    for market in markets:
        if market.get("status") not in set(selection.get("accepted_payload_statuses", [])):
            continue
        if market.get("market_type") != selection.get("market_type"):
            continue
        if selection.get("exclude_provisional") and market.get("is_provisional") is True:
            continue
        if market.get("mve_collection_ticker"):
            continue
        ticker = market.get("ticker")
        event_ticker = market.get("event_ticker")
        close_time = market.get("close_time") or market.get("expiration_time")
        if not all(isinstance(value, str) and value for value in (ticker, event_ticker, close_time)):
            continue
        try:
            close = parse_timestamp(close_time)
        except ValueError:
            continue
        horizon = (close - started).total_seconds()
        if not minimum_horizon <= horizon <= maximum_horizon:
            continue
        grouped[event_ticker].append(market)
        close_by_event[event_ticker] = min(close, close_by_event.get(event_ticker, close))
    candidates = [
        event_ticker
        for event_ticker, values in grouped.items()
        if len(values) >= int(selection["minimum_markets"])
        and len(values) <= int(selection["maximum_markets"])
    ]
    if not candidates:
        raise ValueError("no event satisfies the frozen A1 selection rule")
    selected_event = min(candidates, key=lambda value: (close_by_event[value], value))
    return sorted(grouped[selected_event], key=lambda market: str(market["ticker"]))


def executable_quote(market: Mapping[str, Any]) -> dict[str, Any]:
    quote = {field: market.get(field) for field in QUOTE_FIELDS}
    parsed = {field: decimal_or_none(value) for field, value in quote.items()}
    valid = all(value is not None and Decimal("0") <= value <= Decimal("1") for value in parsed.values())
    if not valid:
        raise ValueError(f"invalid executable quote for {market.get('ticker')}")
    yes_bid = parsed["yes_bid_dollars"]
    yes_ask = parsed["yes_ask_dollars"]
    no_bid = parsed["no_bid_dollars"]
    no_ask = parsed["no_ask_dollars"]
    assert yes_bid is not None and yes_ask is not None and no_bid is not None and no_ask is not None
    return {
        **quote,
        "yes_bid_size_fp": market.get("yes_bid_size_fp"),
        "yes_ask_size_fp": market.get("yes_ask_size_fp"),
        "two_sided": yes_bid > 0 and yes_ask < 1 and no_bid > 0 and no_ask < 1,
        "crossed": yes_bid > yes_ask or no_bid > no_ask,
    }


def audit_partition_records(
    *,
    records: Sequence[Mapping[str, Any]],
    quotes: Sequence[Mapping[str, Any]],
    raw_entries: Sequence[Mapping[str, Any]],
    repo_root: Path,
    expected_snapshots: int,
    expected_markets: Sequence[str],
    request_failures: int,
    collection_started_at: str,
    collection_completed_at: str,
    resolutions: Sequence[Mapping[str, Any]],
    seed_acceptance: Mapping[str, Any],
    exit_acceptance: Mapping[str, Any],
) -> dict[str, Any]:
    contract_violations: list[dict[str, Any]] = []
    record_ids: list[str] = []
    for record in records:
        record_id = str(record.get("record_id", ""))
        record_ids.append(record_id)
        for violation in validate_event_record(record):
            contract_violations.append({"record_id": record_id, "violation": violation})
    duplicate_record_ids = len(record_ids) - len(set(record_ids))
    raw_hash_failures: list[str] = []
    for entry in raw_entries:
        ref = entry.get("raw_payload_ref")
        expected_hash = entry.get("payload_sha256")
        path = repo_root / str(ref)
        if not path.is_file() or sha256_file(path) != expected_hash:
            raw_hash_failures.append(str(ref))
    expected_quote_records = expected_snapshots * len(expected_markets)
    two_sided = sum(1 for quote in quotes if quote.get("two_sided") is True)
    crossed = sum(1 for quote in quotes if quote.get("crossed") is True)
    quote_fraction = len(quotes) / expected_quote_records if expected_quote_records else 0.0
    two_sided_fraction = two_sided / len(quotes) if quotes else 0.0
    total_requests = len(raw_entries)
    failure_fraction = request_failures / total_requests if total_requests else 1.0
    observed_duration = (
        parse_timestamp(collection_completed_at) - parse_timestamp(collection_started_at)
    ).total_seconds()
    resolved = [item for item in resolutions if item.get("resolution_label") in {0, 1}]
    resolved_fraction = len(resolved) / len(resolutions) if resolutions else 0.0
    seed_failures: list[str] = []
    if expected_snapshots < int(seed_acceptance["minimum_snapshots"]):
        seed_failures.append("insufficient_snapshots")
    if len(expected_markets) < int(seed_acceptance["minimum_markets"]):
        seed_failures.append("insufficient_markets")
    if failure_fraction > float(seed_acceptance["maximum_request_failure_fraction"]):
        seed_failures.append("request_failure_fraction_exceeded")
    if quote_fraction < float(seed_acceptance["minimum_quote_record_fraction"]):
        seed_failures.append("quote_coverage_below_threshold")
    if two_sided_fraction < float(seed_acceptance["minimum_two_sided_quote_fraction"]):
        seed_failures.append("two_sided_quote_coverage_below_threshold")
    if duplicate_record_ids > int(seed_acceptance["maximum_duplicate_record_ids"]):
        seed_failures.append("duplicate_record_ids")
    if len(contract_violations) > int(seed_acceptance["maximum_event_contract_violations"]):
        seed_failures.append("event_contract_violations")
    if raw_hash_failures and seed_acceptance.get("require_all_raw_hashes_verified") is True:
        seed_failures.append("raw_hash_verification_failed")
    if crossed:
        seed_failures.append("crossed_quotes_observed")
    exit_failures: list[str] = []
    if observed_duration < float(exit_acceptance["minimum_observation_duration_seconds"]):
        exit_failures.append("observation_duration_below_a1_exit_minimum")
    if resolved_fraction < float(exit_acceptance["minimum_resolved_market_fraction"]):
        exit_failures.append("resolution_linkage_incomplete")
    if exit_acceptance.get("require_resolution_source_and_timestamp") is True:
        if any(not item.get("resolution_source") or not item.get("resolution_ts") for item in resolved):
            exit_failures.append("resolved_market_missing_source_or_timestamp")
    if seed_failures:
        exit_failures.append("seed_gate_failed")
    return {
        "artifact_type": "A1_DATA_QUALITY_REPORT",
        "schema_version": A1_MANIFEST_VERSION,
        "counts": {
            "canonical_records": len(records),
            "quote_records": len(quotes),
            "expected_quote_records": expected_quote_records,
            "markets": len(expected_markets),
            "snapshots": expected_snapshots,
            "raw_responses": len(raw_entries),
            "request_failures": request_failures,
            "resolved_markets": len(resolved),
        },
        "quality": {
            "request_failure_fraction": failure_fraction,
            "quote_record_fraction": quote_fraction,
            "two_sided_quote_fraction": two_sided_fraction,
            "crossed_quote_count": crossed,
            "duplicate_record_ids": duplicate_record_ids,
            "event_contract_violation_count": len(contract_violations),
            "raw_hash_failure_count": len(raw_hash_failures),
            "observed_duration_seconds": observed_duration,
            "resolved_market_fraction": resolved_fraction,
        },
        "event_contract_violations": contract_violations,
        "raw_hash_failures": raw_hash_failures,
        "seed_gate": "PASS" if not seed_failures else "FAIL",
        "seed_gate_failures": seed_failures,
        "a1_exit_gate": "PASS_PENDING_INDEPENDENT_REVIEW" if not exit_failures else "NO_GO",
        "a1_exit_failures": exit_failures,
        "limitations": [
            "REST quote and book snapshots lack a venue event timestamp; arrival time is retained as a declared client-receipt surrogate.",
            "A seed-gate pass proves capture mechanics and lineage only, not cohort adequacy, model validity, alpha, or execution readiness.",
        ],
    }


def load_jsonl(path: Path) -> list[Mapping[str, Any]]:
    records: list[Mapping[str, Any]] = []
    for line_number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not line.strip():
            continue
        value = json.loads(line)
        if not isinstance(value, Mapping):
            raise ValueError(f"{path}:{line_number} is not a JSON object")
        records.append(value)
    return records


def validate_partition_manifest(manifest_path: Path, *, repo_root: Path) -> dict[str, Any]:
    """Recompute a captured partition's hashes and quality decision offline."""

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if not isinstance(manifest, Mapping):
        raise ValueError("manifest must be a JSON object")
    errors: list[str] = []
    if manifest.get("schema_version") != A1_MANIFEST_VERSION:
        errors.append("unsupported_manifest_schema")
    source = manifest.get("source")
    if not isinstance(source, Mapping) or source.get("authentication") != "DISABLED_PUBLIC_ENDPOINTS_ONLY":
        errors.append("manifest_source_is_not_unauthenticated_public")
    spec_ref = manifest.get("spec_ref")
    spec_path = repo_root / str(spec_ref)
    if not spec_path.is_file():
        errors.append("missing_capture_spec")
        spec: Mapping[str, Any] = {}
    else:
        spec = json.loads(spec_path.read_text(encoding="utf-8"))
        errors.extend(f"spec:{error}" for error in validate_capture_spec(spec))
        if sha256_file(spec_path) != manifest.get("spec_sha256"):
            errors.append("capture_spec_hash_mismatch")
    lineage = spec.get("lineage") if isinstance(spec, Mapping) else None
    if isinstance(lineage, Mapping):
        if manifest.get("source_tree_clean_at_start") is not True:
            errors.append("source_tree_was_not_clean_at_capture_start")
        source_files = manifest.get("source_files")
        required_source_files = lineage.get("required_source_files", [])
        if not isinstance(source_files, list):
            errors.append("missing_source_file_manifest")
            source_files = []
        source_file_by_path = {
            str(item.get("path")): item
            for item in source_files
            if isinstance(item, Mapping) and isinstance(item.get("path"), str)
        }
        if set(source_file_by_path) != set(required_source_files):
            errors.append("source_file_manifest_does_not_match_spec")
        revision = manifest.get("code_revision")
        if not isinstance(revision, str) or not revision:
            errors.append("missing_code_revision")
        else:
            for path in required_source_files:
                if path.startswith("/") or ".." in Path(path).parts:
                    errors.append(f"unsafe_source_file_path:{path}")
                    continue
                result = subprocess.run(
                    ["git", "-C", str(repo_root), "show", f"{revision}:{path}"],
                    check=False,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.DEVNULL,
                )
                entry = source_file_by_path.get(path, {})
                if result.returncode != 0:
                    errors.append(f"source_file_missing_at_revision:{path}")
                elif sha256_bytes(result.stdout) != entry.get("sha256"):
                    errors.append(f"source_file_hash_mismatch:{path}")
    partition = manifest_path.parent.resolve()
    artifact_hash_failures: list[str] = []
    artifact_by_name: dict[str, Path] = {}
    artifacts = manifest.get("artifacts")
    if not isinstance(artifacts, list):
        errors.append("missing_artifact_manifest")
        artifacts = []
    for item in artifacts:
        if not isinstance(item, Mapping):
            errors.append("invalid_artifact_entry")
            continue
        path = (repo_root / str(item.get("path"))).resolve()
        if not path.is_relative_to(partition):
            errors.append("artifact_outside_partition")
            continue
        if not path.is_file() or sha256_file(path) != item.get("sha256"):
            artifact_hash_failures.append(str(item.get("path")))
        artifact_by_name[path.name] = path
    if artifact_hash_failures:
        errors.append("artifact_hash_mismatch")
    required = {
        "MARKET_EVENT_LEDGER.jsonl",
        "EXECUTABLE_QUOTE_LEDGER.jsonl",
        "RESOLUTION_LINKAGE.json",
        "DATA_QUALITY_REPORT.json",
    }
    if not required <= set(artifact_by_name):
        errors.append("missing_required_partition_artifact")
    request_log = manifest.get("request_log")
    if not isinstance(request_log, list) or not request_log:
        errors.append("missing_request_log")
        request_log = []
    if any(item.get("method") != "GET" for item in request_log if isinstance(item, Mapping)):
        errors.append("non_get_request_recorded")
    request_failures = sum(
        1 for item in request_log if isinstance(item, Mapping) and item.get("status") != "PASS"
    )
    recalculated: Mapping[str, Any] = {}
    if required <= set(artifact_by_name) and spec:
        records = load_jsonl(artifact_by_name["MARKET_EVENT_LEDGER.jsonl"])
        quotes = load_jsonl(artifact_by_name["EXECUTABLE_QUOTE_LEDGER.jsonl"])
        resolutions_raw = json.loads(artifact_by_name["RESOLUTION_LINKAGE.json"].read_text(encoding="utf-8"))
        stored_quality = json.loads(artifact_by_name["DATA_QUALITY_REPORT.json"].read_text(encoding="utf-8"))
        recalculated = audit_partition_records(
            records=records,
            quotes=quotes,
            raw_entries=[item for item in request_log if isinstance(item, Mapping)],
            repo_root=repo_root,
            expected_snapshots=int(spec["collection"]["snapshot_count"]),
            expected_markets=[str(item) for item in manifest.get("selected_market_tickers", [])],
            request_failures=request_failures,
            collection_started_at=str(manifest.get("collection_started_at")),
            collection_completed_at=str(manifest.get("collection_completed_at")),
            resolutions=[item for item in resolutions_raw if isinstance(item, Mapping)],
            seed_acceptance=spec["seed_acceptance"],
            exit_acceptance=spec["a1_exit_acceptance"],
        )
        if recalculated != stored_quality:
            errors.append("stored_quality_report_mismatch")
        if recalculated.get("seed_gate") != "PASS":
            errors.append("seed_gate_not_passed")
    return {
        "status": "PASS" if not errors else "FAIL",
        "errors": errors,
        "manifest_path": manifest_path.relative_to(repo_root).as_posix(),
        "manifest_sha256": sha256_file(manifest_path),
        "artifact_count": len(artifacts),
        "artifact_hash_failures": artifact_hash_failures,
        "request_count": len(request_log),
        "request_failures": request_failures,
        "credentials_used": False,
        "order_mutation_calls": 0,
        "recalculated_quality": recalculated,
    }
