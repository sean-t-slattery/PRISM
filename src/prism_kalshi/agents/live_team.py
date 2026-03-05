"""PRISM-kalshi vertical: live data agents (isolated).

These agents must NOT import prism_research.*. They may only communicate outward
via prism-director boundary messages.

This module is intentionally implementation-light: the repo ships a mock-first
runnable workflow harness in prism_director.live_kalshi.workflow.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Mapping, Optional


@dataclass
class KalshiConnectorAgent:
    """Authenticate + subscribe to Kalshi streams.

    Output (to director): MarketEventBatch messages only.

    NOTE: This repo does not ship live Kalshi connectivity by default.
    Secrets must come from env/secret store (never committed).
    """

    api_base: str = "https://api.elections.kalshi.com"  # placeholder


@dataclass
class MarketUniverseAgent:
    """Apply market selection rules and maintain rolling active market set.

    Output: ActiveMarketSet diffs.
    """

    min_volume: int = 0


@dataclass
class TradeToEvidenceAgent:
    """Convert raw market events into PRISM evidence.

    Output: EvidenceUpdate.

    Invariants:
    - boundedness
    - monotonic sanity checks
    - no negative volume
    - y_eff <= n_eff
    """


@dataclass
class LivePosteriorAgent:
    """Maintain streaming posterior state per market.

    Must update in O(1) per event batch (running sums), no recompute-from-scratch.

    Output: PosteriorState + PosteriorDiagnostics.
    """


@dataclass
class LiveEvaluatorAgent:
    """Compute live metrics, calibration proxies, drift diagnostics.

    Output: LiveMetrics.
    """


@dataclass
class OpsGuardrailAgent:
    """Guardrails: rate limits, circuit breakers, anomaly detection.

    Output: OpsStatus + Incident events.
    """

    stale_feed_seconds: int = 30
    max_error_rate: float = 0.05
