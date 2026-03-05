from __future__ import annotations

import os
import time
from dataclasses import dataclass
from typing import Any, Dict, Iterable, Iterator, List, Mapping, Optional, Tuple

from src.prism_director.boundary.router import DirectorRouter
from src.prism_director.boundary.schemas import SchemaValidationError
from src.prism_kalshi_live.connectors.kalshi_ws import stream_events_from_jsonl
from src.prism_kalshi_live.mapping.events_to_evidence import batch_to_effective_counts


@dataclass
class LiveKalshiWorkflowConfig:
    run_id: str
    workflow_name: str
    market_ids: List[str]
    batch_size: int = 50
    max_batches: int = 50
    prior_alpha: float = 1.0
    prior_beta: float = 1.0
    mock: bool = True
    fixture_path: Optional[str] = None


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

    This is a runnable harness that is **mock-first** by default (no Kalshi API calls).
    When mock mode is enabled, it consumes fixture events from JSONL and performs
    streaming (O(1)) posterior updates from running sufficient statistics.
    """

    posterior = StreamingPosteriorStore(prior_alpha=cfg.prior_alpha, prior_beta=cfg.prior_beta)

    per_market_timeseries: Dict[str, List[Dict[str, Any]]] = {m: [] for m in cfg.market_ids}
    per_market_diag: Dict[str, Dict[str, Any]] = {m: {} for m in cfg.market_ids}
    metrics_rows: List[Dict[str, Any]] = []
    incidents: List[Dict[str, Any]] = []

    t0 = time.time()

    def _event_source() -> Iterator[Dict[str, Any]]:
        if cfg.mock:
            fixture = cfg.fixture_path
            if fixture is None:
                fixture = os.path.join(
                    os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
                    "prism_kalshi_live",
                    "fixtures",
                    "sample_market_events.jsonl",
                )
            return stream_events_from_jsonl(fixture)
        # Future: plug in real Kalshi connector here.
        return iter(())

    # Batch events per market in arrival order.
    buffers: Dict[str, List[Dict[str, Any]]] = {m: [] for m in cfg.market_ids}

    batch_idx = 0
    for ev in _event_source():
        m = ev.get("market_id")
        if m not in buffers:
            continue
        buffers[m].append(dict(ev))

        # Flush when any buffer reaches batch_size.
        if len(buffers[m]) < cfg.batch_size:
            continue

        events = buffers[m]
        buffers[m] = []

        ts = float(events[-1].get("t", batch_idx))

        # --- PRISM-kalshi emits MarketEventBatch ---
        msg = {
            "run_id": cfg.run_id,
            "market_id": m,
            "ts_min": float(events[0].get("t", ts)),
            "ts_max": float(events[-1].get("t", ts)),
            "events": events,
        }
        router.validate_and_route(
            source_vertical="PRISM-kalshi",
            dest_vertical="prism-director",
            message_type="MarketEventBatch",
            payload=msg,
        )

        # --- TradeToEvidenceAgent emits EvidenceUpdate ---
        y_eff, n_eff, feature_summary = batch_to_effective_counts(events)
        ev_msg = {
            "run_id": cfg.run_id,
            "market_id": m,
            "t": ts,
            "y_eff": float(y_eff),
            "n_eff": float(n_eff),
            "feature_summary": {**feature_summary, "mock": bool(cfg.mock)},
        }
        router.validate_and_route(
            source_vertical="PRISM-kalshi",
            dest_vertical="prism-director",
            message_type="EvidenceUpdate",
            payload=ev_msg,
        )

        post = posterior.update(market_id=m, y_eff=ev_msg["y_eff"], n_eff=ev_msg["n_eff"])
        post_msg = {
            "run_id": cfg.run_id,
            "market_id": m,
            "t": ts,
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
            "t": ts,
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
            "t": ts,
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

        batch_idx += 1
        if batch_idx >= cfg.max_batches:
            break

    # Flush any remaining buffers as final batches (best-effort)
    if batch_idx < cfg.max_batches:
        for m, events in buffers.items():
            if not events:
                continue
            ts = float(events[-1].get("t", batch_idx))
            msg = {
                "run_id": cfg.run_id,
                "market_id": m,
                "ts_min": float(events[0].get("t", ts)),
                "ts_max": float(events[-1].get("t", ts)),
                "events": events,
            }
            router.validate_and_route(
                source_vertical="PRISM-kalshi",
                dest_vertical="prism-director",
                message_type="MarketEventBatch",
                payload=msg,
            )
            y_eff, n_eff, feature_summary = batch_to_effective_counts(events)
            ev_msg = {
                "run_id": cfg.run_id,
                "market_id": m,
                "t": ts,
                "y_eff": float(y_eff),
                "n_eff": float(n_eff),
                "feature_summary": {**feature_summary, "mock": bool(cfg.mock)},
            }
            router.validate_and_route(
                source_vertical="PRISM-kalshi",
                dest_vertical="prism-director",
                message_type="EvidenceUpdate",
                payload=ev_msg,
            )
            post = posterior.update(market_id=m, y_eff=ev_msg["y_eff"], n_eff=ev_msg["n_eff"])
            per_market_timeseries[m].append({"t": ts, **post})

    return {
        "per_market_timeseries": per_market_timeseries,
        "per_market_diagnostics": per_market_diag,
        "metrics_rows": metrics_rows,
        "incidents": incidents,
    }
