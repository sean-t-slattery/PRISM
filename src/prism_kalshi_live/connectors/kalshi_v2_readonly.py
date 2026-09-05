"""Offline validation for frozen Kalshi Trade API V2 read-only fixtures.

This module deliberately has no HTTP or websocket client.  It validates a
small, documented fixture corpus so that the read-only connector cannot quietly
continue to assume the legacy payload shapes.  Fixtures are contract examples,
not venue captures or trading evidence.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Mapping, Sequence


FIXTURE_SCHEMA_VERSION = "prism.kalshi.v2.readonly.fixture.v1"
OFFICIAL_DOCS_PREFIX = "https://docs.kalshi.com/"
READ_ONLY_METHOD = "GET"


class KalshiV2ReadOnlyContractError(ValueError):
    """Raised when a frozen fixture no longer matches the documented shape."""


@dataclass(frozen=True)
class FixtureAudit:
    fixture_id: str
    endpoint: str
    path: str
    payload_sha256: str
    record_count: int
    source_ts_ms: int | None
    cursor: str | None
    normalized_response: Mapping[str, Any]

    def as_dict(self) -> dict[str, Any]:
        return {
            "fixture_id": self.fixture_id,
            "endpoint": self.endpoint,
            "path": self.path,
            "payload_sha256": self.payload_sha256,
            "record_count": self.record_count,
            "source_ts_ms": self.source_ts_ms,
            "cursor": self.cursor,
        }


def _canonical_json(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=True, separators=(",", ":"), sort_keys=True).encode("utf-8")


def payload_sha256(value: Any) -> str:
    """Hash exactly the JSON value preserved in a fixture response."""

    return hashlib.sha256(_canonical_json(value)).hexdigest()


def _as_mapping(value: Any, label: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise KalshiV2ReadOnlyContractError(f"{label} must be an object")
    return value


def _as_list(value: Any, label: str) -> Sequence[Any]:
    if not isinstance(value, list):
        raise KalshiV2ReadOnlyContractError(f"{label} must be an array")
    return value


def _require_fields(record: Mapping[str, Any], fields: Sequence[str], label: str) -> None:
    missing = [field for field in fields if record.get(field) in (None, "")]
    if missing:
        raise KalshiV2ReadOnlyContractError(f"{label} missing required fields: {', '.join(missing)}")


def _require_records(response: Mapping[str, Any], key: str, fields: Sequence[str]) -> list[Mapping[str, Any]]:
    records = _as_list(response.get(key), key)
    normalized: list[Mapping[str, Any]] = []
    for index, raw in enumerate(records):
        record = _as_mapping(raw, f"{key}[{index}]")
        _require_fields(record, fields, f"{key}[{index}]")
        normalized.append(record)
    return normalized


def _parse_rfc3339(value: Any, label: str) -> None:
    if not isinstance(value, str) or not value:
        raise KalshiV2ReadOnlyContractError(f"{label} must be a non-empty RFC3339 timestamp")
    normalized = value[:-1] + "+00:00" if value.endswith("Z") else value
    try:
        parsed = datetime.fromisoformat(normalized)
    except ValueError as exc:
        raise KalshiV2ReadOnlyContractError(f"{label} is not a valid RFC3339 timestamp") from exc
    if parsed.tzinfo is None:
        raise KalshiV2ReadOnlyContractError(f"{label} must include a timezone")


def _source_ts_ms(record: Mapping[str, Any]) -> int | None:
    """Use the documented millisecond field when it is present.

    A seconds field remains preserved in the raw response, but it must not win
    over ``ts_ms`` when both are supplied by a websocket message.
    """

    value = record.get("ts_ms")
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value
    if isinstance(value, str) and value.isdigit():
        return int(value)
    value = record.get("ts")
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return int(float(value) * 1000)
    return None


def _validate_price_levels(levels: Any, label: str) -> None:
    for index, level in enumerate(_as_list(levels, label)):
        values = _as_list(level, f"{label}[{index}]")
        if len(values) != 2 or not all(isinstance(item, str) and item for item in values):
            raise KalshiV2ReadOnlyContractError(
                f"{label}[{index}] must be a [fixed_point_price, fixed_point_count] string pair"
            )


def _expect_cursor(response: Mapping[str, Any], endpoint: str) -> str:
    cursor = response.get("cursor")
    if not isinstance(cursor, str):
        raise KalshiV2ReadOnlyContractError(f"{endpoint} response must include a string cursor")
    return cursor


def _validate_response(endpoint: str, response: Mapping[str, Any]) -> tuple[int, int | None, str | None]:
    """Validate endpoint-specific documented minimum fields.

    This intentionally validates only a stable minimum.  ``response`` is
    preserved in full by :func:`validate_fixture`, including any newly added
    fields, so an API addition cannot be silently discarded by the fixture
    normalizer.
    """

    if endpoint == "markets":
        records = _require_records(
            response,
            "markets",
            ("ticker", "event_ticker", "market_type", "status", "created_time", "updated_time", "close_time"),
        )
        return len(records), None, _expect_cursor(response, endpoint)

    if endpoint == "orderbook":
        book = _as_mapping(response.get("orderbook_fp"), "orderbook_fp")
        _validate_price_levels(book.get("yes_dollars"), "orderbook_fp.yes_dollars")
        _validate_price_levels(book.get("no_dollars"), "orderbook_fp.no_dollars")
        return 1, None, None

    if endpoint == "trades":
        records = _require_records(
            response,
            "trades",
            (
                "trade_id",
                "ticker",
                "count_fp",
                "yes_price_dollars",
                "no_price_dollars",
                "taker_outcome_side",
                "taker_book_side",
                "created_time",
            ),
        )
        return len(records), None, _expect_cursor(response, endpoint)

    if endpoint in {"orders", "order"}:
        if endpoint == "orders":
            records = _require_records(
                response,
                "orders",
                (
                    "order_id",
                    "ticker",
                    "outcome_side",
                    "book_side",
                    "type",
                    "status",
                    "yes_price_dollars",
                    "no_price_dollars",
                    "fill_count_fp",
                    "remaining_count_fp",
                    "initial_count_fp",
                    "created_time",
                    "last_update_time",
                ),
            )
            return len(records), None, _expect_cursor(response, endpoint)
        record = _as_mapping(response.get("order"), "order")
        _require_fields(
            record,
            (
                "order_id",
                "ticker",
                "outcome_side",
                "book_side",
                "status",
                "created_time",
                "last_update_time",
            ),
            "order",
        )
        return 1, None, None

    if endpoint == "fills":
        records = _require_records(
            response,
            "fills",
            (
                "fill_id",
                "order_id",
                "market_ticker",
                "outcome_side",
                "book_side",
                "count_fp",
                "fee_cost",
                "created_time",
            ),
        )
        return len(records), None, _expect_cursor(response, endpoint)

    if endpoint == "positions":
        market_positions = _require_records(
            response,
            "market_positions",
            ("ticker", "position_fp", "market_exposure_dollars", "fees_paid_dollars", "last_updated_ts"),
        )
        event_positions = _require_records(
            response,
            "event_positions",
            ("event_ticker", "event_exposure_dollars", "fees_paid_dollars"),
        )
        return len(market_positions) + len(event_positions), None, _expect_cursor(response, endpoint)

    if endpoint == "websocket_trade":
        _require_fields(response, ("type", "sid", "seq", "msg"), "websocket_trade")
        if response.get("type") != "trade":
            raise KalshiV2ReadOnlyContractError("websocket_trade.type must be trade")
        message = _as_mapping(response.get("msg"), "websocket_trade.msg")
        _require_fields(
            message,
            (
                "trade_id",
                "market_ticker",
                "yes_price_dollars",
                "no_price_dollars",
                "count_fp",
                "taker_outcome_side",
                "taker_book_side",
                "ts",
                "ts_ms",
            ),
            "websocket_trade.msg",
        )
        return 1, _source_ts_ms(message), None

    if endpoint == "websocket_orderbook_snapshot":
        _require_fields(response, ("type", "sid", "seq", "msg"), "websocket_orderbook_snapshot")
        if response.get("type") != "orderbook_snapshot":
            raise KalshiV2ReadOnlyContractError("websocket_orderbook_snapshot.type must be orderbook_snapshot")
        message = _as_mapping(response.get("msg"), "websocket_orderbook_snapshot.msg")
        _require_fields(message, ("market_ticker", "market_id", "yes_dollars_fp", "no_dollars_fp"), "snapshot.msg")
        _validate_price_levels(message.get("yes_dollars_fp"), "snapshot.msg.yes_dollars_fp")
        _validate_price_levels(message.get("no_dollars_fp"), "snapshot.msg.no_dollars_fp")
        return 1, None, None

    if endpoint == "websocket_orderbook_delta":
        _require_fields(response, ("type", "sid", "seq", "msg"), "websocket_orderbook_delta")
        if response.get("type") != "orderbook_delta":
            raise KalshiV2ReadOnlyContractError("websocket_orderbook_delta.type must be orderbook_delta")
        message = _as_mapping(response.get("msg"), "websocket_orderbook_delta.msg")
        _require_fields(
            message,
            ("market_ticker", "market_id", "price_dollars", "delta_fp", "side", "ts", "ts_ms"),
            "delta.msg",
        )
        return 1, _source_ts_ms(message), None

    raise KalshiV2ReadOnlyContractError(f"unknown fixture endpoint: {endpoint}")


def _path_matches(endpoint: str, path: str) -> bool:
    static = {
        "markets": "/trade-api/v2/markets",
        "trades": "/trade-api/v2/markets/trades",
        "orders": "/trade-api/v2/portfolio/orders",
        "fills": "/trade-api/v2/portfolio/fills",
        "positions": "/trade-api/v2/portfolio/positions",
        "websocket_trade": "/trade-api/ws/v2",
        "websocket_orderbook_snapshot": "/trade-api/ws/v2",
        "websocket_orderbook_delta": "/trade-api/ws/v2",
    }
    if endpoint == "orderbook":
        return path.startswith("/trade-api/v2/markets/") and path.endswith("/orderbook")
    if endpoint == "order":
        prefix = "/trade-api/v2/portfolio/orders/"
        return path.startswith(prefix) and bool(path[len(prefix) :])
    return path == static.get(endpoint)


def validate_fixture(fixture: Mapping[str, Any]) -> FixtureAudit:
    """Validate one synthetic/redacted documented-shape fixture.

    The returned response is a JSON round-trip copy of the input response, so
    unknown API fields survive normalization exactly.
    """

    if fixture.get("schema_version") != FIXTURE_SCHEMA_VERSION:
        raise KalshiV2ReadOnlyContractError("unsupported fixture schema_version")
    fixture_id = fixture.get("fixture_id")
    endpoint = fixture.get("endpoint")
    if not isinstance(fixture_id, str) or not fixture_id:
        raise KalshiV2ReadOnlyContractError("fixture_id must be a non-empty string")
    if not isinstance(endpoint, str) or not endpoint:
        raise KalshiV2ReadOnlyContractError("endpoint must be a non-empty string")
    if fixture.get("provenance") != "DOCUMENTED_SHAPE_SYNTHETIC_NON_VENUE_CAPTURE":
        raise KalshiV2ReadOnlyContractError("fixture provenance must state that it is not a venue capture")
    source_url = fixture.get("source_url")
    if not isinstance(source_url, str) or not source_url.startswith(OFFICIAL_DOCS_PREFIX):
        raise KalshiV2ReadOnlyContractError("source_url must point to the official Kalshi documentation")
    _parse_rfc3339(fixture.get("source_checked_at"), "source_checked_at")
    _parse_rfc3339(fixture.get("arrival_ts"), "arrival_ts")

    request = _as_mapping(fixture.get("request"), "request")
    method = request.get("method")
    path = request.get("path")
    if method != READ_ONLY_METHOD:
        raise KalshiV2ReadOnlyContractError("fixture request method must be GET under the read-only program boundary")
    if not isinstance(path, str) or not _path_matches(endpoint, path):
        raise KalshiV2ReadOnlyContractError(f"fixture path does not match documented {endpoint} endpoint")

    response = _as_mapping(fixture.get("response"), "response")
    record_count, source_ts_ms, cursor = _validate_response(endpoint, response)
    preserved_response = json.loads(json.dumps(response, ensure_ascii=True))
    return FixtureAudit(
        fixture_id=fixture_id,
        endpoint=endpoint,
        path=path,
        payload_sha256=payload_sha256(response),
        record_count=record_count,
        source_ts_ms=source_ts_ms,
        cursor=cursor,
        normalized_response=preserved_response,
    )


def load_fixture(path: Path) -> Mapping[str, Any]:
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise KalshiV2ReadOnlyContractError(f"invalid JSON fixture {path}") from exc
    return _as_mapping(raw, str(path))


def audit_fixture_corpus(directory: Path) -> dict[str, Any]:
    """Validate a frozen corpus and its fixture-only lifecycle joins.

    The audit never imports the HTTP client or initiates a network connection.
    It proves only that local documented-shape fixtures and read-path assumptions
    are internally coherent; it is explicitly not a credential, host, venue,
    or execution proof.
    """

    results: list[FixtureAudit] = []
    failures: list[dict[str, str]] = []
    paths = sorted(path for path in directory.glob("*.json") if path.name != "manifest.json")
    if not paths:
        failures.append({"fixture": str(directory), "reason": "no_fixture_files"})
    for path in paths:
        try:
            results.append(validate_fixture(load_fixture(path)))
        except KalshiV2ReadOnlyContractError as exc:
            failures.append({"fixture": path.name, "reason": str(exc)})

    endpoint_counts: dict[str, int] = {}
    order_ids: set[str] = set()
    fill_order_ids: set[str] = set()
    invalid_order_statuses: list[str] = []
    for result in results:
        endpoint_counts[result.endpoint] = endpoint_counts.get(result.endpoint, 0) + 1
        response = result.normalized_response
        if result.endpoint == "orders":
            for order in response.get("orders", []):
                order_ids.add(str(order["order_id"]))
                if order.get("status") not in {"resting", "canceled", "executed"}:
                    invalid_order_statuses.append(str(order["order_id"]))
        elif result.endpoint == "order":
            order = response.get("order", {})
            order_ids.add(str(order["order_id"]))
            if order.get("status") not in {"resting", "canceled", "executed"}:
                invalid_order_statuses.append(str(order["order_id"]))
        elif result.endpoint == "fills":
            fill_order_ids.update(str(fill["order_id"]) for fill in response.get("fills", []))

    required_endpoints = {
        "markets",
        "orderbook",
        "trades",
        "orders",
        "order",
        "fills",
        "positions",
        "websocket_trade",
        "websocket_orderbook_snapshot",
        "websocket_orderbook_delta",
    }
    missing_endpoints = sorted(required_endpoints - set(endpoint_counts))
    if missing_endpoints:
        failures.append({"fixture": "corpus", "reason": "missing_endpoints:" + ",".join(missing_endpoints)})
    unmatched_fill_order_ids = sorted(fill_order_ids - order_ids)
    if unmatched_fill_order_ids:
        failures.append({"fixture": "lifecycle", "reason": "unmatched_fill_order_ids:" + ",".join(unmatched_fill_order_ids)})
    if invalid_order_statuses:
        failures.append({"fixture": "lifecycle", "reason": "invalid_order_statuses:" + ",".join(sorted(invalid_order_statuses))})
    for result in results:
        if result.endpoint in {"websocket_trade", "websocket_orderbook_delta"} and result.source_ts_ms is None:
            failures.append({"fixture": result.fixture_id, "reason": "missing_preferred_ts_ms"})

    return {
        "artifact_type": "A0_KALSHI_V2_READONLY_FIXTURE_CONFORMANCE",
        "schema_version": FIXTURE_SCHEMA_VERSION,
        "fixture_directory": directory.as_posix(),
        "summary": {
            "status": "PASS" if not failures else "FAIL",
            "fixture_count": len(results),
            "failure_count": len(failures),
            "endpoint_count": len(endpoint_counts),
        },
        "endpoint_counts": dict(sorted(endpoint_counts.items())),
        "fixtures": [result.as_dict() for result in results],
        "lifecycle": {
            "join_key": "order_id",
            "order_ids": sorted(order_ids),
            "fill_order_ids": sorted(fill_order_ids),
            "unmatched_fill_order_ids": unmatched_fill_order_ids,
            "invalid_order_statuses": sorted(invalid_order_statuses),
        },
        "failures": failures,
        "limitations": [
            "All fixtures are synthetic/redacted documented-shape examples, not responses captured from a Kalshi host.",
            "A passing fixture audit does not prove credentials, host reachability, TLS, clock tolerance, pagination behavior, websocket health, balances, positions, fills, fees, idempotency, reconciliation, or permission to submit an order.",
            "The transport boundary remains read-only: only GET fixture requests are accepted and all order mutation methods remain retired.",
        ],
    }
