from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, Iterable, List, Mapping, Optional, Set, Tuple


# Deterministic reason codes (priority ordered)
REASON_ORDER: Tuple[str, ...] = (
    "E_DUPLICATE_ORDER",
    "E_DUPLICATE_NONCE",
    "E_MISSING_FIELD",
    "E_BAD_TYPE",
    "E_METADATA_INTEGRITY",
    "E_MARKET_NOT_WHITELISTED",
    "E_PRICE_OUT_OF_BOUNDS",
    "E_QTY_OUT_OF_BOUNDS",
    "E_CAPITAL_INSUFFICIENT",
    "E_NOTIONAL_LIMIT",
    "OK",
)


@dataclass
class ControlPlaneConfig:
    market_whitelist: Set[str]
    account_capital: Mapping[str, float]
    min_price: float = 0.01
    max_price: float = 0.99
    min_qty: int = 1
    max_qty: int = 1000
    max_notional_per_order: float = 5000.0


@dataclass
class ValidationResult:
    row_index: int
    order_id: str
    is_valid: bool
    reason_code: str
    reason_detail: str
    notional: float


@dataclass
class TriggerDecision:
    row_index: int
    order_id: str
    action: str
    severity: str
    reason_code: str
    notes: str = ""


@dataclass
class PretradeValidator:
    cfg: ControlPlaneConfig
    _seen_order_ids: Set[str] = field(default_factory=set)
    _seen_nonces: Set[str] = field(default_factory=set)

    def validate_rows(self, rows: Iterable[Mapping[str, Any]]) -> List[ValidationResult]:
        return [self.validate_row(i, row) for i, row in enumerate(rows)]

    def validate_row(self, row_index: int, row: Mapping[str, Any]) -> ValidationResult:
        order_id = str(row.get("order_id", ""))
        account_id = row.get("account_id")
        nonce = row.get("nonce")

        if order_id in self._seen_order_ids:
            return self._fail(row_index, order_id, "E_DUPLICATE_ORDER", "order_id already processed", 0.0)
        if nonce is not None and str(nonce) in self._seen_nonces:
            return self._fail(row_index, order_id, "E_DUPLICATE_NONCE", "nonce already processed", 0.0)

        required_fields = ("order_id", "account_id", "market_id", "side", "price", "qty", "metadata")
        for f in required_fields:
            if f not in row:
                return self._fail(row_index, order_id, "E_MISSING_FIELD", f"missing field: {f}", 0.0)

        if not isinstance(row.get("metadata"), Mapping):
            return self._fail(row_index, order_id, "E_BAD_TYPE", "metadata must be a mapping", 0.0)

        try:
            market_id = str(row["market_id"])
            side = str(row["side"]).upper()
            price = float(row["price"])
            qty = int(row["qty"])
            account_id = str(row["account_id"])
            notional = price * qty
        except (TypeError, ValueError):
            return self._fail(row_index, order_id, "E_BAD_TYPE", "price/qty/account_id malformed", 0.0)

        metadata = row["metadata"]
        if not self._metadata_integrity_ok(metadata):
            return self._fail(row_index, order_id, "E_METADATA_INTEGRITY", "metadata missing required integrity fields", notional)

        if market_id not in self.cfg.market_whitelist:
            return self._fail(row_index, order_id, "E_MARKET_NOT_WHITELISTED", f"market not in whitelist: {market_id}", notional)

        if side not in {"YES", "NO"}:
            return self._fail(row_index, order_id, "E_BAD_TYPE", f"side invalid: {side}", notional)

        if not (self.cfg.min_price <= price <= self.cfg.max_price):
            return self._fail(row_index, order_id, "E_PRICE_OUT_OF_BOUNDS", f"price {price:.4f} outside [{self.cfg.min_price}, {self.cfg.max_price}]", notional)

        if not (self.cfg.min_qty <= qty <= self.cfg.max_qty):
            return self._fail(row_index, order_id, "E_QTY_OUT_OF_BOUNDS", f"qty {qty} outside [{self.cfg.min_qty}, {self.cfg.max_qty}]", notional)

        available = float(self.cfg.account_capital.get(account_id, 0.0))
        if notional > available:
            return self._fail(row_index, order_id, "E_CAPITAL_INSUFFICIENT", f"notional {notional:.2f} exceeds available {available:.2f}", notional)

        if notional > self.cfg.max_notional_per_order:
            return self._fail(
                row_index,
                order_id,
                "E_NOTIONAL_LIMIT",
                f"notional {notional:.2f} exceeds max_notional_per_order {self.cfg.max_notional_per_order:.2f}",
                notional,
            )

        self._seen_order_ids.add(order_id)
        if nonce is not None:
            self._seen_nonces.add(str(nonce))

        return ValidationResult(
            row_index=row_index,
            order_id=order_id,
            is_valid=True,
            reason_code="OK",
            reason_detail="validated",
            notional=notional,
        )

    @staticmethod
    def _metadata_integrity_ok(metadata: Mapping[str, Any]) -> bool:
        strategy_id = metadata.get("strategy_id")
        signal_version = metadata.get("signal_version")
        checksum = metadata.get("checksum")
        event_ts = metadata.get("event_ts")

        if not strategy_id or not isinstance(strategy_id, str):
            return False
        if not signal_version or not isinstance(signal_version, str):
            return False
        if not checksum or not isinstance(checksum, str) or len(checksum) < 8:
            return False
        if not event_ts or not isinstance(event_ts, str):
            return False
        try:
            datetime.fromisoformat(event_ts.replace("Z", "+00:00"))
        except ValueError:
            return False
        return True

    @staticmethod
    def _fail(row_index: int, order_id: str, code: str, detail: str, notional: float) -> ValidationResult:
        return ValidationResult(
            row_index=row_index,
            order_id=order_id,
            is_valid=False,
            reason_code=code,
            reason_detail=detail,
            notional=notional,
        )


@dataclass
class TriggerEngine:
    def apply(self, results: Iterable[ValidationResult]) -> List[TriggerDecision]:
        out: List[TriggerDecision] = []
        for r in results:
            if r.is_valid:
                out.append(
                    TriggerDecision(
                        row_index=r.row_index,
                        order_id=r.order_id,
                        action="PLACE_ORDER",
                        severity="info",
                        reason_code=r.reason_code,
                        notes="pretrade validation passed",
                    )
                )
            else:
                out.append(
                    TriggerDecision(
                        row_index=r.row_index,
                        order_id=r.order_id,
                        action="BLOCK_ORDER",
                        severity="high",
                        reason_code=r.reason_code,
                        notes=r.reason_detail,
                    )
                )
        return out


def default_trigger_table() -> List[Dict[str, str]]:
    table = []
    for code in REASON_ORDER:
        if code == "OK":
            table.append({"reason_code": code, "action": "PLACE_ORDER", "severity": "info"})
        else:
            sev = "high" if code.startswith("E_") else "warn"
            table.append({"reason_code": code, "action": "BLOCK_ORDER", "severity": sev})
    return table


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
