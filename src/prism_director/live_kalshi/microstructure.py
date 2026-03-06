from __future__ import annotations

import json
import os
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Dict, Iterable, List, Mapping, Optional

from src.prism_director.boundary.router import redact


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


@dataclass
class OrderbookSnapshotWriter:
    """Persist minimal best-bid/ask snapshots for later backtests (Stage 7).

    File format: JSONL
      {run_id, market_id, t, best_bid, best_ask, spread, ts_utc}

    No secrets; pass through redact() defensively.
    """

    out_dir: str
    run_id: str

    def write(self, *, market_id: str, t: float, best_bid: Optional[float], best_ask: Optional[float]) -> None:
        os.makedirs(self.out_dir, exist_ok=True)
        path = os.path.join(self.out_dir, "orderbook_best_quotes.jsonl")
        spread = None
        if best_bid is not None and best_ask is not None:
            spread = best_ask - best_bid
        obj = {
            "run_id": self.run_id,
            "market_id": market_id,
            "t": t,
            "best_bid": best_bid,
            "best_ask": best_ask,
            "spread": spread,
            "ts_utc": _utc_now_iso(),
        }
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps(redact(obj), sort_keys=True) + "\n")
