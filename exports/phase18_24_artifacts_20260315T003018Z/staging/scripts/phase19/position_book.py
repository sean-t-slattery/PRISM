from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from typing import Any, Dict

from state_store import StateStore


POSITION_BOOK = "position_book.json"


@dataclass
class FillEffect:
    market_id: str
    strategy_id: str
    side: str
    qty: float
    price: float


class PositionBook:
    def __init__(self, store: StateStore) -> None:
        self.store = store
        self.data: Dict[str, Any] = self.store.read_json(
            POSITION_BOOK,
            default={
                "as_of_ts": self.store.now_iso(),
                "inventory_by_market": {},
                "exposure_by_strategy": {},
                "avg_cost_by_market": {},
            },
        )

    def apply_fill(self, fill: FillEffect) -> None:
        inv = defaultdict(float, self.data.get("inventory_by_market", {}))
        exp = defaultdict(float, self.data.get("exposure_by_strategy", {}))
        avg_cost = defaultdict(float, self.data.get("avg_cost_by_market", {}))

        sign = 1.0 if fill.side.upper() in ("BUY", "YES") else -1.0
        old_qty = float(inv[fill.market_id])
        new_qty = old_qty + sign * float(fill.qty)
        inv[fill.market_id] = new_qty

        exp[fill.strategy_id] += abs(float(fill.qty) * float(fill.price))

        if abs(new_qty) > 1e-12:
            prev_notional = abs(old_qty) * float(avg_cost[fill.market_id])
            add_notional = abs(float(fill.qty)) * float(fill.price)
            avg_cost[fill.market_id] = (prev_notional + add_notional) / max(abs(old_qty) + abs(float(fill.qty)), 1e-12)
        else:
            avg_cost[fill.market_id] = 0.0

        self.data = {
            "as_of_ts": self.store.now_iso(),
            "inventory_by_market": dict(inv),
            "exposure_by_strategy": dict(exp),
            "avg_cost_by_market": dict(avg_cost),
        }
        self.store.atomic_write_json(POSITION_BOOK, self.data)

    def snapshot(self) -> Dict[str, Any]:
        return dict(self.data)
