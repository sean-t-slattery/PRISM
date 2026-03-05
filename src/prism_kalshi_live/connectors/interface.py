"""Connector interface for PRISM-kalshi live ingestion.

This module defines the *only* interface the director workflow should depend on
for Kalshi market discovery and event streaming.

Hard constraints:
- Read-only (no trading)
- Secrets via environment variables only
- Outputs normalized python dict payloads (never raw client objects)
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, Iterator, List, Mapping, Optional, Protocol


@dataclass(frozen=True)
class MarketRef:
    market_id: str
    event_ticker: Optional[str] = None
    yes_bid: Optional[float] = None
    yes_ask: Optional[float] = None
    volume: Optional[float] = None
    expiration_ts: Optional[float] = None
    title: Optional[str] = None


class KalshiConnector(Protocol):
    def list_markets(self, filters: Mapping[str, Any]) -> List[MarketRef]:
        ...

    def stream_events(
        self,
        markets: List[MarketRef],
        *,
        since: Optional[float] = None,
        batch_size: int = 50,
        heartbeat_s: int = 15,
    ) -> Iterator[Dict[str, Any]]:
        """Yield normalized event dicts.

        The director workflow is responsible for wrapping these into MarketEventBatch.
        """

        ...

    def close(self) -> None:
        ...
