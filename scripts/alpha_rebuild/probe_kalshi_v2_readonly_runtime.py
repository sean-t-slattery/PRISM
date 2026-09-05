#!/usr/bin/env python3
"""Capture redacted Kalshi V2 runtime conformance evidence using reads only.

Raw account responses are written with mode 0600 below the git-ignored
``.openclaw`` directory.  The report is safe to review or version: it contains
only hosts, field names, counts, hashes, timings, gate results, and hashed
identifiers.  The REST transport rejects every non-GET method and the
WebSocket probe sends only one public ``subscribe`` command.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import stat
import subprocess
import sys
import time
import uuid
from collections import Counter
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence
from urllib.parse import urlparse


REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.prism_kalshi_live.connectors.kalshi_rest import KalshiRestClient
from src.prism_kalshi_live.connectors.kalshi_ws_readonly import (
    probe_orderbook_subscription,
    websocket_url_for_rest_base,
)


SCHEMA_VERSION = "prism.kalshi.v2.runtime.readonly.v1"
OFFICIAL_REFERENCES = (
    "https://docs.kalshi.com/getting_started/api_environments",
    "https://docs.kalshi.com/getting_started/quick_start_authenticated_requests",
    "https://docs.kalshi.com/api-reference/market/get-markets",
    "https://docs.kalshi.com/api-reference/market/get-market-orderbook",
    "https://docs.kalshi.com/api-reference/market/get-trades",
    "https://docs.kalshi.com/api-reference/orders/get-orders",
    "https://docs.kalshi.com/api-reference/portfolio/get-fills",
    "https://docs.kalshi.com/api-reference/portfolio/get-positions",
    "https://docs.kalshi.com/api-reference/exchange/get-user-data-timestamp",
    "https://docs.kalshi.com/websockets/orderbook-updates",
)
RECORD_KEYS = (
    "markets",
    "trades",
    "orders",
    "fills",
    "market_positions",
    "event_positions",
    "api_keys",
)
_HTTP_STATUS = re.compile(r"HTTP error\s+(\d+)")


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def canonical_json_bytes(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=True, separators=(",", ":"), sort_keys=True).encode("utf-8")


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha256_text(value: str) -> str:
    return sha256_bytes(value.encode("utf-8"))


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _record_shape(payload: Mapping[str, Any]) -> dict[str, Any]:
    groups: dict[str, Any] = {}
    for key in RECORD_KEYS:
        values = payload.get(key)
        if not isinstance(values, list):
            continue
        field_union: set[str] = set()
        for value in values:
            if isinstance(value, Mapping):
                field_union.update(str(field) for field in value)
        groups[key] = {"count": len(values), "field_union": sorted(field_union)}
    return groups


def _safe_error(exc: Exception) -> dict[str, Any]:
    match = _HTTP_STATUS.search(str(exc))
    return {
        "error_type": type(exc).__name__,
        "http_status": int(match.group(1)) if match else None,
        "detail_redacted": True,
    }


def _private_write(path: Path, payload: Any) -> None:
    encoded = json.dumps(payload, indent=2, ensure_ascii=True, sort_keys=True).encode("utf-8") + b"\n"
    descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(descriptor, "wb") as handle:
        handle.write(encoded)


class CaptureWriter:
    def __init__(self, run_dir: Path) -> None:
        self.run_dir = run_dir
        self.entries: list[dict[str, Any]] = []
        self.run_dir.mkdir(parents=True, exist_ok=False, mode=0o700)
        os.chmod(self.run_dir, 0o700)

    def capture(
        self,
        *,
        capture_id: str,
        payload: Mapping[str, Any],
        request: Mapping[str, Any],
        started_at: str,
        arrival_ts: str,
        elapsed_ms: float,
    ) -> dict[str, Any]:
        filename = f"{len(self.entries) + 1:02d}_{capture_id}.json"
        path = self.run_dir / filename
        _private_write(path, payload)
        compact = canonical_json_bytes(payload)
        entry = {
            "capture_id": capture_id,
            "method": "GET",
            "request": dict(request),
            "started_at": started_at,
            "arrival_ts": arrival_ts,
            "ingested_at": utc_now(),
            "elapsed_ms": round(elapsed_ms, 3),
            "raw_payload_ref": path.relative_to(REPO_ROOT).as_posix(),
            "raw_file_sha256": sha256_file(path),
            "payload_sha256": sha256_bytes(compact),
            "payload_bytes": len(compact),
            "top_level_fields": sorted(str(key) for key in payload),
            "record_groups": _record_shape(payload),
            "cursor_present": "cursor" in payload,
            "cursor_has_more": bool(payload.get("cursor")) if "cursor" in payload else None,
        }
        self.entries.append(entry)
        return entry

    def write_manifest(self, metadata: Mapping[str, Any]) -> tuple[Path, str]:
        path = self.run_dir / "manifest.json"
        manifest = {
            "artifact_type": "KALSHI_V2_PRIVATE_RUNTIME_CAPTURE_MANIFEST",
            "schema_version": SCHEMA_VERSION,
            "generated_at": utc_now(),
            "permissions": "directory=0700,files=0600",
            "metadata": dict(metadata),
            "captures": self.entries,
        }
        _private_write(path, manifest)
        return path, sha256_file(path)


def _request_and_capture(
    *,
    writer: CaptureWriter,
    capture_id: str,
    request: Mapping[str, Any],
    call: Callable[[], Mapping[str, Any]],
) -> tuple[Mapping[str, Any] | None, dict[str, Any]]:
    started_at = utc_now()
    started_clock = time.monotonic()
    try:
        payload = call()
        if not isinstance(payload, Mapping):
            raise TypeError("Kalshi response was not a JSON object")
        arrival_ts = utc_now()
        entry = writer.capture(
            capture_id=capture_id,
            payload=payload,
            request=request,
            started_at=started_at,
            arrival_ts=arrival_ts,
            elapsed_ms=(time.monotonic() - started_clock) * 1000,
        )
        return payload, {"status": "PASS", **entry}
    except Exception as exc:
        return None, {
            "capture_id": capture_id,
            "method": "GET",
            "request": dict(request),
            "started_at": started_at,
            "arrival_ts": utc_now(),
            "elapsed_ms": round((time.monotonic() - started_clock) * 1000, 3),
            "status": "FAIL",
            **_safe_error(exc),
        }


def _expected_public_read_error(call: Callable[[], Mapping[str, Any]]) -> dict[str, Any]:
    """Exercise one harmless public missing-endpoint path without retaining its body."""

    started_at = utc_now()
    started_clock = time.monotonic()
    try:
        call()
    except Exception as exc:
        error = _safe_error(exc)
        return {
            "status": "PASS" if error.get("http_status") in {400, 404} else "FAIL",
            "expected_statuses": [400, 404],
            "started_at": started_at,
            "arrival_ts": utc_now(),
            "elapsed_ms": round((time.monotonic() - started_clock) * 1000, 3),
            **error,
        }
    return {
        "status": "FAIL",
        "reason": "unexpected_success_for_nonexistent_public_endpoint",
        "started_at": started_at,
        "arrival_ts": utc_now(),
        "elapsed_ms": round((time.monotonic() - started_clock) * 1000, 3),
    }


def _paginated_capture(
    *,
    writer: CaptureWriter,
    name: str,
    path: str,
    fetch: Callable[[Mapping[str, Any]], Mapping[str, Any]],
    record_keys: Sequence[str],
    params: Mapping[str, Any],
    max_pages: int,
) -> tuple[list[Mapping[str, Any]], list[dict[str, Any]], str]:
    cursor: str | None = None
    seen_cursors: set[str] = set()
    records: list[Mapping[str, Any]] = []
    checks: list[dict[str, Any]] = []
    terminal = "EMPTY_CURSOR"
    for page_number in range(1, max_pages + 1):
        page_params = dict(params)
        if cursor:
            page_params["cursor"] = cursor
        public_params = {
            "keys": sorted(page_params),
            "limit": page_params.get("limit"),
            "cursor_supplied": bool(cursor),
        }
        payload, check = _request_and_capture(
            writer=writer,
            capture_id=f"{name}_page_{page_number}",
            request={"path": path, "params": public_params},
            call=lambda page_params=page_params: fetch(page_params),
        )
        checks.append(check)
        if payload is None:
            terminal = "REQUEST_FAILED"
            break
        for key in record_keys:
            values = payload.get(key)
            if isinstance(values, list):
                records.extend(value for value in values if isinstance(value, Mapping))
        raw_cursor = payload.get("cursor")
        if not isinstance(raw_cursor, str) or not raw_cursor:
            terminal = "EMPTY_CURSOR"
            break
        if raw_cursor in seen_cursors:
            terminal = "REPEATED_CURSOR"
            break
        seen_cursors.add(raw_cursor)
        cursor = raw_cursor
    else:
        terminal = "MAX_PAGES_WITH_CURSOR_REMAINING"
    return records, checks, terminal


def _environment_from_host(host: str) -> str:
    if host in {"demo-api.kalshi.co", "external-api.demo.kalshi.co"}:
        return "demo"
    if host in {"api.elections.kalshi.com", "external-api.kalshi.com"}:
        return "production"
    return "unknown"


def _recommended_rest_base(environment: str) -> str:
    if environment == "demo":
        return "https://external-api.demo.kalshi.co/trade-api/v2"
    if environment == "production":
        return "https://external-api.kalshi.com/trade-api/v2"
    raise ValueError("Configured KALSHI_BASE_URL is not an official demo or production host")


def _active_credential_metadata(api_keys: Mapping[str, Any] | None) -> dict[str, Any]:
    environment_selector = os.environ.get("KALSHI_ENV", "").strip().lower()
    if environment_selector == "demo":
        active_id = os.environ.get("KALSHI_DEMO_API_KEY_ID")
        private_key_path = os.environ.get("KALSHI_DEMO_PRIVATE_KEY_PATH")
        variable_family = "KALSHI_DEMO_*"
    else:
        active_id = os.environ.get("KALSHI_KEY_ID")
        private_key_path = os.environ.get("KALSHI_PRIVATE_KEY_PATH")
        variable_family = "KALSHI_*"
    matched: list[Mapping[str, Any]] = []
    if api_keys is not None and active_id:
        values = api_keys.get("api_keys")
        if isinstance(values, list):
            matched = [value for value in values if isinstance(value, Mapping) and value.get("api_key_id") == active_id]
    scopes = sorted({str(scope) for scope in (matched[0].get("scopes", []) if matched else [])})
    key_path = Path(private_key_path) if private_key_path else None
    key_mode = None
    if key_path and key_path.exists():
        key_mode = stat.S_IMODE(key_path.stat().st_mode)
    least_privilege = "PASS_READ_ONLY" if scopes and set(scopes) <= {"read"} else "FAIL_WRITE_SCOPE_PRESENT" if "write" in scopes else "UNVERIFIED"
    return {
        "variable_family": variable_family,
        "key_id_configured": bool(active_id),
        "private_key_path_configured": bool(private_key_path),
        "private_key_readable": bool(key_path and key_path.is_file() and os.access(key_path, os.R_OK)),
        "private_key_mode_octal": f"{key_mode:04o}" if key_mode is not None else None,
        "active_key_found_in_account_listing": bool(matched),
        "active_key_scopes": scopes,
        "least_privilege": least_privilege,
        "identifiers_redacted": True,
    }


def _as_decimal(value: Any) -> Decimal | None:
    try:
        return Decimal(str(value))
    except (InvalidOperation, ValueError):
        return None


def _hash_ids(values: Sequence[str]) -> list[str]:
    return sorted(sha256_text(value) for value in values)


def _lifecycle_summary(
    *,
    orders: Sequence[Mapping[str, Any]],
    fills: Sequence[Mapping[str, Any]],
    positions: Sequence[Mapping[str, Any]],
    pagination: Mapping[str, str],
) -> dict[str, Any]:
    order_by_id = {str(order.get("order_id")): order for order in orders if order.get("order_id")}
    fills_by_order: dict[str, list[Mapping[str, Any]]] = {}
    for fill in fills:
        order_id = fill.get("order_id")
        if order_id:
            fills_by_order.setdefault(str(order_id), []).append(fill)
    unmatched = sorted(set(fills_by_order) - set(order_by_id))
    count_mismatches: list[str] = []
    for order_id, matching_fills in fills_by_order.items():
        order = order_by_id.get(order_id)
        if not order:
            continue
        reported = _as_decimal(order.get("fill_count_fp"))
        observed_values = [_as_decimal(fill.get("count_fp")) for fill in matching_fills]
        if reported is None or any(value is None for value in observed_values):
            count_mismatches.append(order_id)
            continue
        observed = sum((value for value in observed_values if value is not None), Decimal("0"))
        if observed != reported:
            count_mismatches.append(order_id)
    invalid_fee_rows = [
        str(fill.get("fill_id", "missing-fill-id"))
        for fill in fills
        if _as_decimal(fill.get("fee_cost")) is None
    ]
    status_counts = Counter(str(order.get("status", "missing")) for order in orders)
    complete_pagination = all(value == "EMPTY_CURSOR" for value in pagination.values())
    return {
        "orders_observed": len(orders),
        "fills_observed": len(fills),
        "positions_observed": len(positions),
        "order_status_counts": dict(sorted(status_counts.items())),
        "fill_join_key": "order_id",
        "matched_fill_order_ids": len(set(fills_by_order) & set(order_by_id)),
        "unmatched_fill_order_id_hashes": _hash_ids(unmatched),
        "fill_count_mismatch_order_id_hashes": _hash_ids(count_mismatches),
        "invalid_fee_fill_id_hashes": _hash_ids(invalid_fee_rows),
        "pagination_terminal_state": dict(pagination),
        "pagination_complete": complete_pagination,
        "status": (
            "PASS"
            if not unmatched and not count_mismatches and not invalid_fee_rows and complete_pagination
            else "PARTIAL_OR_FAIL"
        ),
        "identifiers_redacted": True,
    }


def _source_hashes() -> dict[str, str]:
    paths = {
        "runtime_probe": Path(__file__).resolve(),
        "rest_connector": REPO_ROOT / "src/prism_kalshi_live/connectors/kalshi_rest.py",
        "websocket_probe": REPO_ROOT / "src/prism_kalshi_live/connectors/kalshi_ws_readonly.py",
    }
    return {name: sha256_file(path) for name, path in paths.items()}


def _git_head() -> str:
    completed = subprocess.run(
        ["git", "-C", str(REPO_ROOT), "rev-parse", "HEAD"],
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    return completed.stdout.strip()


def _write_report(path: Path, report: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f".{path.name}.{uuid.uuid4().hex}.tmp")
    temporary.write_text(json.dumps(report, indent=2, ensure_ascii=True, sort_keys=True) + "\n", encoding="utf-8")
    temporary.replace(path)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run a strictly read-only Kalshi V2 runtime conformance probe.")
    parser.add_argument(
        "--acknowledge-read-only",
        action="store_true",
        help="Required acknowledgement that this command may issue GETs and one public WebSocket subscription.",
    )
    parser.add_argument(
        "--private-root",
        type=Path,
        default=Path(".openclaw/alpha-rebuild/kalshi-runtime"),
        help="Git-ignored root for mode-0600 raw responses.",
    )
    parser.add_argument("--out", type=Path, help="Optional redacted JSON report path.")
    parser.add_argument("--timeout", type=float, default=12.0)
    parser.add_argument("--max-pages", type=int, default=10)
    args = parser.parse_args()

    if not args.acknowledge_read_only:
        raise SystemExit("Refusing network access without --acknowledge-read-only")
    if args.timeout <= 0 or args.max_pages < 1:
        raise SystemExit("--timeout and --max-pages must be positive")

    configured = KalshiRestClient(require_auth=True, timeout_s=args.timeout, max_retries=1)
    parsed = urlparse(configured.base_url)
    configured_host = str(parsed.hostname or "")
    environment = _environment_from_host(configured_host)
    recommended_base = _recommended_rest_base(environment)
    public_configured = KalshiRestClient(
        base_url=configured.base_url,
        timeout_s=args.timeout,
        max_retries=1,
        use_auth=False,
    )
    public_production = KalshiRestClient(
        base_url="https://external-api.kalshi.com/trade-api/v2",
        timeout_s=args.timeout,
        max_retries=1,
        use_auth=False,
    )
    dedicated_authenticated = KalshiRestClient(
        base_url=recommended_base,
        timeout_s=args.timeout,
        max_retries=1,
        require_auth=True,
    )

    root = args.private_root if args.private_root.is_absolute() else REPO_ROOT / args.private_root
    private_boundary = (REPO_ROOT / ".openclaw").resolve()
    if not root.resolve().is_relative_to(private_boundary):
        raise SystemExit("--private-root must remain below the repository's git-ignored .openclaw directory")
    root.mkdir(parents=True, exist_ok=True, mode=0o700)
    os.chmod(root, 0o700)
    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ") + "-" + uuid.uuid4().hex[:8]
    writer = CaptureWriter(root / run_id)
    checks: list[dict[str, Any]] = []

    _, exchange_status = _request_and_capture(
        writer=writer,
        capture_id="configured_exchange_status",
        request={"path": "/exchange/status", "params": {}},
        call=public_configured.get_exchange_status,
    )
    checks.append(exchange_status)

    market_records, market_checks, market_pagination = _paginated_capture(
        writer=writer,
        name="configured_markets",
        path="/markets",
        fetch=public_configured.list_markets,
        record_keys=("markets",),
        params={"status": "open", "limit": 2},
        max_pages=2,
    )
    checks.extend(market_checks)
    selected_ticker = next((str(market.get("ticker")) for market in market_records if market.get("ticker")), None)

    if selected_ticker:
        _, orderbook_check = _request_and_capture(
            writer=writer,
            capture_id="configured_orderbook",
            request={"path_template": "/markets/{ticker}/orderbook", "ticker_sha256": sha256_text(selected_ticker)},
            call=lambda: public_configured.get_orderbook(market_id=selected_ticker),
        )
        checks.append(orderbook_check)
        _, trades_check = _request_and_capture(
            writer=writer,
            capture_id="configured_trades",
            request={"path": "/markets/trades", "ticker_sha256": sha256_text(selected_ticker), "limit": 10},
            call=lambda: public_configured.get_trades(market_id=selected_ticker, limit=10),
        )
        checks.append(trades_check)

    nonexistent_path = "/__prism_a0_readonly_missing_endpoint__"
    error_taxonomy_check = _expected_public_read_error(
        lambda: public_configured._request_json(nonexistent_path, method="GET")
    )

    _, production_public_check = _request_and_capture(
        writer=writer,
        capture_id="production_public_exchange_status",
        request={"path": "/exchange/status", "params": {}, "authentication": "disabled"},
        call=public_production.get_exchange_status,
    )
    checks.append(production_public_check)

    _, user_timestamp_check = _request_and_capture(
        writer=writer,
        capture_id="configured_user_data_timestamp",
        request={"path": "/exchange/user_data_timestamp", "params": {}},
        call=configured.get_user_data_timestamp,
    )
    checks.append(user_timestamp_check)
    _, balance_check = _request_and_capture(
        writer=writer,
        capture_id="configured_balance",
        request={"path": "/portfolio/balance", "params": {}},
        call=configured.get_portfolio_balance,
    )
    checks.append(balance_check)

    orders, order_checks, order_pagination = _paginated_capture(
        writer=writer,
        name="configured_orders",
        path="/portfolio/orders",
        fetch=configured.get_orders,
        record_keys=("orders",),
        params={"limit": 1000},
        max_pages=args.max_pages,
    )
    fills, fill_checks, fill_pagination = _paginated_capture(
        writer=writer,
        name="configured_fills",
        path="/portfolio/fills",
        fetch=configured.get_fills,
        record_keys=("fills",),
        params={"limit": 1000},
        max_pages=args.max_pages,
    )
    positions, position_checks, position_pagination = _paginated_capture(
        writer=writer,
        name="configured_positions",
        path="/portfolio/positions",
        fetch=configured.get_positions,
        record_keys=("market_positions", "event_positions"),
        params={"limit": 1000},
        max_pages=args.max_pages,
    )
    checks.extend(order_checks + fill_checks + position_checks)

    api_keys, api_key_check = _request_and_capture(
        writer=writer,
        capture_id="configured_api_keys",
        request={"path": "/api_keys", "params": {}},
        call=configured.get_api_keys,
    )
    checks.append(api_key_check)
    credential = _active_credential_metadata(api_keys)

    _, dedicated_host_check = _request_and_capture(
        writer=writer,
        capture_id="dedicated_host_user_data_timestamp",
        request={"path": "/exchange/user_data_timestamp", "params": {}, "host_role": "recommended"},
        call=dedicated_authenticated.get_user_data_timestamp,
    )
    checks.append(dedicated_host_check)

    websocket_check: dict[str, Any]
    if selected_ticker:
        ws_url = websocket_url_for_rest_base(configured.base_url)
        started_at = utc_now()
        started_clock = time.monotonic()
        try:
            websocket_payload = probe_orderbook_subscription(
                market_ticker=selected_ticker,
                ws_url=ws_url,
                timeout_s=args.timeout,
            )
            entry = writer.capture(
                capture_id="dedicated_websocket_orderbook",
                payload=websocket_payload,
                request={
                    "path": "/trade-api/ws/v2",
                    "application_command": "subscribe",
                    "channel": "orderbook_delta",
                    "ticker_sha256": sha256_text(selected_ticker),
                },
                started_at=started_at,
                arrival_ts=utc_now(),
                elapsed_ms=(time.monotonic() - started_clock) * 1000,
            )
            websocket_check = {
                "status": (
                    "PASS"
                    if websocket_payload.get("subscription_confirmed") and websocket_payload.get("snapshot_received")
                    else "FAIL"
                ),
                "subscription_confirmed": bool(websocket_payload.get("subscription_confirmed")),
                "snapshot_received": bool(websocket_payload.get("snapshot_received")),
                "message_types": websocket_payload.get("message_types", []),
                "tls_version": websocket_payload.get("tls_version"),
                "cipher": websocket_payload.get("cipher"),
                **entry,
            }
        except Exception as exc:
            websocket_check = {
                "status": "FAIL",
                "started_at": started_at,
                "arrival_ts": utc_now(),
                "elapsed_ms": round((time.monotonic() - started_clock) * 1000, 3),
                **_safe_error(exc),
            }
    else:
        websocket_check = {"status": "NOT_RUN", "reason": "no_open_market_ticker"}

    lifecycle = _lifecycle_summary(
        orders=orders,
        fills=fills,
        positions=positions,
        pagination={
            "orders": order_pagination,
            "fills": fill_pagination,
            "positions": position_pagination,
        },
    )
    manifest_path, manifest_sha256 = writer.write_manifest(
        {
            "run_id": run_id,
            "configured_environment": environment,
            "configured_host": configured_host,
            "method_allowlist": ["GET"],
            "websocket_application_command_allowlist": ["subscribe"],
        }
    )

    rest_pass = bool(checks) and all(check.get("status") == "PASS" for check in checks)
    credential_read_only = credential["least_privilege"] == "PASS_READ_ONLY"
    websocket_pass = websocket_check.get("status") == "PASS"
    lifecycle_pass = lifecycle["status"] == "PASS"
    public_error_pass = error_taxonomy_check.get("status") == "PASS"
    authenticated_production = environment == "production" and rest_pass
    exit_ready = (
        rest_pass
        and credential_read_only
        and websocket_pass
        and lifecycle_pass
        and public_error_pass
        and authenticated_production
    )

    report = {
        "artifact_type": "A0_KALSHI_V2_RUNTIME_READONLY_CONFORMANCE",
        "schema_version": SCHEMA_VERSION,
        "generated_at": utc_now(),
        "official_references": list(OFFICIAL_REFERENCES),
        "code": {
            "git_head": _git_head(),
            "source_file_sha256": _source_hashes(),
            "working_tree_note": "Runtime evidence was produced from the stated git HEAD plus the uncommitted alpha-rebuild change set.",
        },
        "program_boundary": {
            "rest_method_allowlist": ["GET"],
            "websocket_application_command_allowlist": ["subscribe"],
            "websocket_channel": "orderbook_delta",
            "order_mutation_calls": 0,
            "connector_mutation_surface": "RETIRED_FAIL_CLOSED",
        },
        "target": {
            "configured_environment": environment,
            "configured_host": configured_host,
            "configured_base_path": parsed.path,
            "recommended_rest_host": urlparse(recommended_base).hostname,
            "production_public_host_checked": "external-api.kalshi.com",
            "identifiers_redacted": True,
        },
        "credential": credential,
        "rest_checks": checks,
        "market_pagination_probe": {
            "terminal_state": market_pagination,
            "records_observed": len(market_records),
            "maximum_pages": 2,
        },
        "runtime_error_taxonomy": {
            "case": "public_nonexistent_endpoint",
            "method": "GET",
            "path_sha256": sha256_text(nonexistent_path),
            **error_taxonomy_check,
        },
        "lifecycle_reconciliation": lifecycle,
        "websocket_check": websocket_check,
        "raw_capture": {
            "manifest_ref": manifest_path.relative_to(REPO_ROOT).as_posix(),
            "manifest_sha256": manifest_sha256,
            "directory_mode": "0700",
            "file_mode": "0600",
            "version_control": "IGNORED_BY_.gitignore_.openclaw_rule",
        },
        "gates": {
            "configured_environment_rest_host_auth": "PASS" if rest_pass else "FAIL",
            "account_lifecycle_reconciliation": "PASS" if lifecycle_pass else "FAIL_OR_PARTIAL",
            "authenticated_websocket_subscription": "PASS" if websocket_pass else "FAIL_OR_NOT_RUN",
            "public_not_found_error_contract": "PASS" if public_error_pass else "FAIL",
            "credential_least_privilege": credential["least_privilege"],
            "production_authenticated_lifecycle": "PASS" if authenticated_production else "NOT_RUN_WITH_PRODUCTION_CREDENTIAL",
            "a0_2_exit": "PASS" if exit_ready else "NO_GO",
        },
        "verdict": "PASS_A0_2" if exit_ready else "PARTIAL_RUNTIME_EVIDENCE_A0_2_REMAINS_NO_GO",
        "limitations": [
            "Successful reads do not authorize order creation, amendment, decrease, cancellation, or a trading pilot.",
            "The active credential must be read-only scoped before this evidence can satisfy the least-privilege gate.",
            "A demo credential does not establish authenticated production lifecycle compatibility.",
            "The private raw capture is local evidence, not an eligible A1 cohort and not an alpha artifact.",
            "REST snapshots are not atomic; the user-data timestamp bounds freshness but cannot eliminate inter-request state changes.",
            "Only a harmless public not-found response was exercised; authentication, throttling, retry-after, and server-error behavior remain untested at runtime.",
        ],
    }

    encoded = json.dumps(report, indent=2, ensure_ascii=True, sort_keys=True) + "\n"
    if args.out:
        output = args.out if args.out.is_absolute() else REPO_ROOT / args.out
        _write_report(output, report)
    print(encoded, end="")
    if not exit_ready:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
