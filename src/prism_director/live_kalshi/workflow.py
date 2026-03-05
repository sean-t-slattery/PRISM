from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Any, Dict, Iterable, List, Mapping, Optional, Tuple

from src.prism_director.boundary.router import DirectorRouter
from src.prism_director.boundary.schemas import SchemaValidationError


@dataclass
class LiveKalshiWorkflowConfig:
    run_id: str
    workflow_name: str
    market_ids: List[str]
    batch_size: int = 10
    max_batches: int = 5
    prior_alpha: float = 1.0
    prior_beta: float = 1.0


class StreamingPosteriorStore:
    """O(1) streaming sufficient-statistics updates per market."""

    def __init__(self, prior_alpha: float, prior_beta: float):
        self._prior_alpha = prior_alpha
        self._prior_beta = prior_beta
        self._state: Dict[str, Dict[str, float]] = {}

    def get(self, market_id: str) -> Dict[str, float]:
        if market_id not in self._state:
            self._state[market_id] = {
                "alpha": float(self._prior_alpha),
                "beta": float(self._prior_beta),
            }
        return self._state[market_id]

    def update(self, *, market_id: str, y_eff: float, n_eff: float) -> Dict[str, float]:
        st = self.get(market_id)
        st["alpha"] += float(y_eff)
        st["beta"] += float(n_eff - y_eff)
        a, b = st["alpha"], st["beta"]
        mean = a / (a + b)
        var = (a * b) / (((a + b) ** 2) * (a + b + 1.0))
        return {"alpha": a, "beta": b, "mean": mean, "var": var}


def run_live_kalshi_prism_test(
    *,
    router: DirectorRouter,
    cfg: LiveKalshiWorkflowConfig,
) -> Dict[str, Any]:
    """Run a minimal end-to-end live workflow.

    This is a runnable harness that uses a MOCK event stream (no Kalshi API calls).
    It exists to validate isolation + streaming update behavior and to generate
    the required run artifacts deterministically.
    """

    posterior = StreamingPosteriorStore(prior_alpha=cfg.prior_alpha, prior_beta=cfg.prior_beta)

    per_market_timeseries: Dict[str, List[Dict[str, Any]]] = {m: [] for m in cfg.market_ids}
    per_market_diag: Dict[str, Dict[str, Any]] = {m: {} for m in cfg.market_ids}
    metrics_rows: List[Dict[str, Any]] = []
    incidents: List[Dict[str, Any]] = []

    t0 = time.time()

    for batch_idx in range(cfg.max_batches):
        # --- PRISM-kalshi emits MarketEventBatch (mocked) ---
        for m in cfg.market_ids:
            events = [{"type": "trade", "side": "YES", "size": 1.0, "t": batch_idx}]
            msg = {
                "run_id": cfg.run_id,
                "market_id": m,
                "ts_min": float(batch_idx),
                "ts_max": float(batch_idx) + 0.001,
                "events": events,
            }
            router.validate_and_route(
                source_vertical="PRISM-kalshi",
                dest_vertical="prism-director",
                message_type="MarketEventBatch",
                payload=msg,
            )

            # --- TradeToEvidenceAgent emits EvidenceUpdate ---
            # In reality this would aggregate a batch; here we just do 1 YES trade.
            ev = {
                "run_id": cfg.run_id,
                "market_id": m,
                "t": float(batch_idx),
                "y_eff": 1.0,
                "n_eff": 1.0,
                "feature_summary": {"n_events": len(events), "mock": True},
            }
            router.validate_and_route(
                source_vertical="PRISM-kalshi",
                dest_vertical="prism-director",
                message_type="EvidenceUpdate",
                payload=ev,
            )

            post = posterior.update(market_id=m, y_eff=ev["y_eff"], n_eff=ev["n_eff"])
            post_msg = {
                "run_id": cfg.run_id,
                "market_id": m,
                "t": float(batch_idx),
                **post,
            }
            router.validate_and_route(
                source_vertical="PRISM-kalshi",
                dest_vertical="prism-director",
                message_type="PosteriorState",
                payload=post_msg,
            )
            per_market_timeseries[m].append({"t": post_msg["t"], **post})

            # --- LiveEvaluatorAgent emits LiveMetrics ---
            latency_ms = (time.time() - t0) * 1000.0
            metrics = {
                "run_id": cfg.run_id,
                "market_id": m,
                "t": float(batch_idx),
                "latency_ms": float(latency_ms),
                "data_quality_flags": [],
                "score_proxy": float(post["mean"]),
            }
            router.validate_and_route(
                source_vertical="PRISM-kalshi",
                dest_vertical="prism-director",
                message_type="LiveMetrics",
                payload=metrics,
            )
            metrics_rows.append(metrics)

            # --- RedactedDiagnosticsSummary allowed to research (no raw trades) ---
            diag = {
                "run_id": cfg.run_id,
                "market_id": m,
                "t": float(batch_idx),
                "stability_flags": [],
                "drift_flags": [],
            }
            router.validate_and_route(
                source_vertical="PRISM-kalshi",
                dest_vertical="PRISM-research",
                message_type="RedactedDiagnosticsSummary",
                payload=diag,
            )
            per_market_diag[m] = {"latest": diag}

    return {
        "per_market_timeseries": per_market_timeseries,
        "per_market_diagnostics": per_market_diag,
        "metrics_rows": metrics_rows,
        "incidents": incidents,
    }
