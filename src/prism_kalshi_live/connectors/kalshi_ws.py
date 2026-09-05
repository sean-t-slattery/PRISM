"""Kalshi streaming client.

If websocket streaming is unavailable (no WS library / unreliable runtime), this
module provides a **REST polling fallback** that yields incremental events.

Read-only only (no trading).
"""

from __future__ import annotations

import json
import time
from dataclasses import dataclass
from typing import Any, Dict, Iterator, List, Optional

from .kalshi_rest import KalshiRestClient


def stream_events_from_jsonl(path: str) -> Iterator[Dict[str, Any]]:
    """Yield event dicts from a JSONL fixture file."""

    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            yield json.loads(line)


@dataclass
class KalshiPollingStreamer:
    """REST polling fallback that yields trade events and periodic heartbeats.

    This is intentionally conservative and minimal; it can be swapped later for
    a true websocket client while preserving the same event normalization.
    """

    rest: KalshiRestClient

    def stream_trade_events(
        self,
        *,
        market_id: str,
        since: Optional[float] = None,
        poll_s: float = 1.0,
        heartbeat_s: int = 15,
    ) -> Iterator[Dict[str, Any]]:
        last_emit = time.time()
        cursor = since
        while True:
            now = time.time()
            if heartbeat_s and (now - last_emit) >= heartbeat_s:
                yield {"type": "heartbeat", "t": now, "market_id": market_id}
                last_emit = now

            data = self.rest.get_trades(market_id=market_id, since=cursor)
            trades = data.get("trades") or data.get("data") or []
            # Normalize each trade to a PRISM event dict.
            for tr in trades:
                # Prefer the current V2 fixed-point/canonical direction
                # fields while retaining legacy fallbacks for historical
                # fixtures.  ``ts_ms`` wins whenever it is supplied.
                ts_ms = tr.get("ts_ms")
                if isinstance(ts_ms, (int, float)) and not isinstance(ts_ms, bool):
                    t = float(ts_ms) / 1000.0
                else:
                    t = tr.get("ts") or tr.get("timestamp") or tr.get("time") or now
                side = tr.get("taker_outcome_side") or tr.get("outcome_side") or tr.get("side") or tr.get("yes_no")
                price = tr.get("yes_price_dollars") or tr.get("price")
                qty = tr.get("count_fp") or tr.get("quantity") or tr.get("qty") or tr.get("count")
                ev = {
                    "type": "trade",
                    "t": float(t) if isinstance(t, (int, float)) else now,
                    "market_id": market_id,
                    "side": side,
                    "price": price,
                    "quantity": qty,
                }
                yield ev
                cursor = ev["t"]
                last_emit = time.time()

            time.sleep(poll_s)
