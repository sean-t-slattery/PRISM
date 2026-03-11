from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any, Dict, List, Optional


class PaperOrderRouter:
    """Explicit paper-order routing sink.

    This module records simulated order intents only and never performs real trading.
    """

    def __init__(self, out_path: str):
        self._path = Path(out_path)
        self._path.parent.mkdir(parents=True, exist_ok=True)

    def maybe_route(self, *, run_id: str, market_id: str, posterior_mean: float, t: float, min_edge: float = 0.03) -> Optional[Dict[str, Any]]:
        # Placeholder rule: route paper order intent only when posterior is materially away from 0.5.
        edge = float(posterior_mean) - 0.5
        if abs(edge) < float(min_edge):
            return None
        side = "YES" if edge > 0 else "NO"
        order = {
            "run_id": run_id,
            "market_id": market_id,
            "ts": float(t),
            "mode": "paper",
            "side": side,
            "edge": float(edge),
            "notional": 1.0,
            "routed_at": float(time.time()),
        }
        self._append(order)
        return order

    def _append(self, row: Dict[str, Any]) -> None:
        with self._path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(row, sort_keys=True) + "\n")

    def path(self) -> str:
        return str(self._path)
