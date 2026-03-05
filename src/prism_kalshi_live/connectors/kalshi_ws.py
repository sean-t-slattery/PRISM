"""Mock-first Kalshi WebSocket wrapper.

Defines a connector boundary so the LIVE_KALSHI workflow can swap between:
- fixture stream (default)
- real WS stream (future)

Read-only only (no trading).
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any, Dict, Iterable, Iterator, Optional


@dataclass
class KalshiWsClient:
    ws_url: str = "wss://trading-api.kalshi.com"  # placeholder

    def stream_events(self, *args: Any, **kwargs: Any) -> Iterator[Dict[str, Any]]:
        # Mock-first stub.
        if False:
            yield {}
        return iter(())


def stream_events_from_jsonl(path: str) -> Iterator[Dict[str, Any]]:
    """Yield event dicts from a JSONL fixture file."""

    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            yield json.loads(line)
