"""Canonical workflow registry for prism-director.

This is the single source of truth for workflow definitions that prism-director
can run. Workflows define isolated verticals, their agent DAGs, and the only
permitted cross-vertical message flows (via DirectorRouter).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Mapping, Optional

from src.prism_director.boundary.router import DirectorRouter, Route, RouterConfig


@dataclass(frozen=True)
class WorkflowDef:
    name: str
    description: str
    verticals: List[str]
    dag: Mapping[str, List[str]]  # agent -> downstream agents in same vertical
    router: DirectorRouter
    knobs: Dict[str, Any]


def _live_kalshi_router() -> DirectorRouter:
    allowed = {
        # PRISM-kalshi -> director (storage/dashboard)
        Route("PRISM-kalshi", "prism-director", "MarketEventBatch"),
        Route("PRISM-kalshi", "prism-director", "ActiveMarketSet"),
        Route("PRISM-kalshi", "prism-director", "EvidenceUpdate"),
        Route("PRISM-kalshi", "prism-director", "PosteriorState"),
        Route("PRISM-kalshi", "prism-director", "LiveMetrics"),
        Route("PRISM-kalshi", "prism-director", "RedactedDiagnosticsSummary"),
        # PRISM-kalshi -> director -> PRISM-research (STRICTLY redacted summaries)
        Route("PRISM-kalshi", "PRISM-research", "RedactedDiagnosticsSummary"),
        # PRISM-research -> director -> PRISM-kalshi (ONLY frozen artifact references)
        Route("PRISM-research", "PRISM-kalshi", "FrozenArtifact"),
        Route("PRISM-research", "prism-director", "ResearchAdvisory"),
        Route("PRISM-research", "prism-director", "FrozenArtifact"),
    }
    return DirectorRouter(RouterConfig(allowed_routes=allowed))


LIVE_KALSHI_PRISM_TEST = WorkflowDef(
    name="LIVE_KALSHI_PRISM_TEST",
    description=(
        "Streaming live Kalshi ingestion -> PRISM-compatible evidence -> streaming posterior + metrics. "
        "Enforces strict vertical isolation via prism-director router policies."
    ),
    verticals=["PRISM-kalshi", "PRISM-research", "prism-director"],
    dag={
        # PRISM-kalshi vertical DAG
        "KalshiConnectorAgent": ["MarketUniverseAgent"],
        "MarketUniverseAgent": ["TradeToEvidenceAgent"],
        "TradeToEvidenceAgent": ["LivePosteriorAgent"],
        "LivePosteriorAgent": ["LiveEvaluatorAgent"],
        "LiveEvaluatorAgent": [],
        # Ops subscribes to all stages (fan-in)
        "OpsGuardrailAgent": [
            "KalshiConnectorAgent",
            "MarketUniverseAgent",
            "TradeToEvidenceAgent",
            "LivePosteriorAgent",
            "LiveEvaluatorAgent",
        ],
        # PRISM-research (offline)
        "ResearchArtifactExporterAgent": [],
        "ResearchSanityCheckAgent": [],
        # prism-director
        "DirectorRouter": [],
        "RunArtifactWriter": [],
    },
    router=_live_kalshi_router(),
    knobs={
        "market_filters": {
            "series": [],
            "tickers": [],
            "event_type_allowlist": [],
            "min_volume": 0,
            "max_bid_ask_spread": None,
        },
        "streaming": {
            "batch_size": 50,
            "update_cadence_ms": 250,
        },
        "pause_thresholds": {
            "stale_feed_seconds": 30,
            "max_error_rate": 0.05,
        },
        "artifact_pins": {
            "prior_template_artifact_id": None,
            "calibration_table_artifact_id": None,
            "feature_mapping_artifact_id": None,
        },
        "infra_services": {
            "kill_switch_path": "data/live_kalshi/infra/global_kill_switch.json",
            "state_store_path": "data/live_kalshi/infra/live_state_store.json",
            "paper_orders_path": "data/live_kalshi/infra/paper_orders.jsonl",
        },
    },
)


KALSHI_MARKET_DISCOVERY_AND_SELECTION = WorkflowDef(
    name="KALSHI_MARKET_DISCOVERY_AND_SELECTION",
    description="Discover and rank research-valid Kalshi markets for PRISM live testing (no inference pipeline).",
    verticals=["PRISM-kalshi", "prism-director"],
    dag={
        "KalshiConnectorAgent": ["MarketUniverseAgent"],
        "MarketUniverseAgent": [],
        "DirectorRouter": [],
        "RunArtifactWriter": [],
    },
    router=_live_kalshi_router(),
    knobs={
        "filters": {
            "status": "open",
            "min_hours_to_close": 48,
            "volume_threshold": 500,
            "max_spread": 0.25,
        }
    },
)


WORKFLOWS: Dict[str, WorkflowDef] = {
    LIVE_KALSHI_PRISM_TEST.name: LIVE_KALSHI_PRISM_TEST,
    KALSHI_MARKET_DISCOVERY_AND_SELECTION.name: KALSHI_MARKET_DISCOVERY_AND_SELECTION,
}
