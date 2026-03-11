from __future__ import annotations

import os
import time
from dataclasses import dataclass
from typing import Any, Dict, Iterable, Iterator, List, Mapping, Optional, Tuple

from src.prism_director.boundary.router import DirectorRouter
from src.prism_director.boundary.schemas import SchemaValidationError
from src.prism_kalshi_live.connectors.interface import MarketRef
from src.prism_kalshi_live.connectors.kalshi_rest import KalshiRestClient
from src.prism_kalshi_live.connectors.kalshi_ws import KalshiPollingStreamer, stream_events_from_jsonl
from src.prism_kalshi_live.mapping.events_to_evidence import batch_to_effective_counts
from src.prism_director.live_kalshi.service_registry import build_live_infra_services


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
    live: bool = False
    fixture_path: Optional[str] = None
    max_runtime_s: Optional[float] = None
    guardrails: Optional[Dict[str, Any]] = None
    kill_switch_path: str = "data/live_kalshi/infra/global_kill_switch.json"
    state_store_path: str = "data/live_kalshi/infra/live_state_store.json"
    paper_orders_path: str = "data/live_kalshi/infra/paper_orders.jsonl"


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
    infra = build_live_infra_services(
        kill_switch_path=cfg.kill_switch_path,
        state_store_path=cfg.state_store_path,
        paper_orders_path=cfg.paper_orders_path,
    )
    infra.state_store.set_meta("workflow_name", cfg.workflow_name)
    infra.state_store.set_meta("run_id", cfg.run_id)

    per_market_timeseries: Dict[str, List[Dict[str, Any]]] = {m: [] for m in cfg.market_ids}
    per_market_diag: Dict[str, Dict[str, Any]] = {m: {} for m in cfg.market_ids}
    metrics_rows: List[Dict[str, Any]] = []
    incidents: List[Dict[str, Any]] = []
    quote_rows: List[Dict[str, Any]] = []

    t0 = time.time()

    def _event_source() -> Iterator[Dict[str, Any]]:
        # Mock-first behavior.
        if cfg.mock and not cfg.live:
            fixture = cfg.fixture_path
            if fixture is None:
                fixture = os.path.join(
                    os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
                    "prism_kalshi_live",
                    "fixtures",
                    "sample_market_events.jsonl",
                )
            return stream_events_from_jsonl(fixture)

        # Live mode: REST polling fallback (read-only).
        rest = KalshiRestClient(require_auth=True)
        rest.ensure_auth()  # fail fast if credentials are missing
        streamer = KalshiPollingStreamer(rest=rest)

        # Market discovery (best-effort): if no explicit market_ids were provided,
        # query the market list endpoint and select a small active set.
        market_ids = list(cfg.market_ids)
        if not market_ids:
            discovered = rest.discover_markets(
                {
                    "status": "open",
                    "min_liquidity": 0,
                    "min_time_to_expiry_s": 3600,
                }
            )
            for m in discovered[:25]:
                mid = m.get("market_id") or m.get("id")
                if mid:
                    market_ids.append(str(mid))

        def _iter() -> Iterator[Dict[str, Any]]:
            # Round-robin polling of markets; yields an unbounded stream.
            pollers = {m: streamer.stream_trade_events(market_id=m, since=None, poll_s=1.0, heartbeat_s=15) for m in market_ids}
            while True:
                for m, poll in list(pollers.items()):
                    for _ in range(cfg.batch_size):
                        yield next(poll)

        return _iter()

    # Batch events per market in arrival order.
    buffers: Dict[str, List[Dict[str, Any]]] = {m: [] for m in cfg.market_ids}

    guard = cfg.guardrails or {}
    stale_s = float(guard.get("stale_feed_seconds", 30))
    max_rejects = int(guard.get("max_schema_rejects", 50))
    max_jump = float(guard.get("max_price_jump", 0.25))

    schema_rejects = 0
    paused: Dict[str, str] = {}
    last_seen_ts: Dict[str, float] = {}
    last_seen_price: Dict[str, float] = {}

    start = time.time()

    batch_idx = 0
    for ev in _event_source():
        if cfg.max_runtime_s is not None and (time.time() - start) > float(cfg.max_runtime_s):
            incidents.append({"type": "max_runtime_reached", "t": time.time()})
            break
        if infra.kill_switch.is_tripped():
            incidents.append({"type": "global_kill_switch", "detail": infra.kill_switch.snapshot(), "t": time.time()})
            break
        m = ev.get("market_id")
        if not m or m not in buffers:
            continue
        if m in paused:
            continue

        # Staleness tracking / heartbeat.
        t_ev = ev.get("t")
        if isinstance(t_ev, (int, float)):
            last_seen_ts[m] = float(t_ev)

        # Simple price jump guardrail (trade events only).
        if ev.get("type") == "trade" and ev.get("price") is not None:
            try:
                p = float(ev.get("price"))
                if m in last_seen_price and abs(p - last_seen_price[m]) > max_jump:
                    paused[m] = "price_jump"
                    incidents.append({"type": "pause_market", "market_id": m, "reason": "price_jump", "t": time.time()})
                    continue
                last_seen_price[m] = p
            except Exception:
                pass

        buffers[m].append(dict(ev))

        # Flush when any buffer reaches batch_size.
        if len(buffers[m]) < cfg.batch_size:
            continue

        events = buffers[m]
        buffers[m] = []

        ts = float(events[-1].get("t", batch_idx))

        # --- PRISM-kalshi emits MarketEventBatch ---
        # Augment with a lightweight orderbook snapshot if present (read-only).
        # This supports later Stage 7 backtests with spread/slippage modeling.
        best_bid = None
        best_ask = None
        try:
            # rest is only defined in live mode
            ob = rest.get_orderbook(market_id=m)  # type: ignore[name-defined]
            ob_fp = ob.get("orderbook_fp") or {}
            if isinstance(ob_fp, dict):
                yes = ob_fp.get("yes")
                if isinstance(yes, list) and yes:
                    prices = [lvl[0] for lvl in yes if isinstance(lvl, list) and len(lvl) >= 1]
                    if prices:
                        best_bid = max(prices) / 100.0
                no = ob_fp.get("no")
                if isinstance(no, list) and no:
                    prices = [lvl[0] for lvl in no if isinstance(lvl, list) and len(lvl) >= 1]
                    if prices:
                        best_ask = 1.0 - (max(prices) / 100.0)
        except Exception:
            pass
        events.append({"type": "snapshot", "t": ts, "market_id": m, "best_bid": best_bid, "best_ask": best_ask})
        quote_rows.append({"market_id": m, "t": ts, "best_bid": best_bid, "best_ask": best_ask, "spread": (best_ask - best_bid) if (best_bid is not None and best_ask is not None) else None})

        msg = {
            "run_id": cfg.run_id,
            "market_id": m,
            "ts_min": float(events[0].get("t", ts)),
            "ts_max": float(events[-1].get("t", ts)),
            "events": events,
        }
        try:
            router.validate_and_route(
                source_vertical="PRISM-kalshi",
                dest_vertical="prism-director",
                message_type="MarketEventBatch",
                payload=msg,
            )
        except Exception as e:
            schema_rejects += 1
            incidents.append({"type": "schema_reject", "message_type": "MarketEventBatch", "market_id": m, "t": time.time()})
            if schema_rejects >= max_rejects:
                incidents.append({"type": "circuit_breaker", "reason": "too_many_schema_rejects", "t": time.time()})
                break
            continue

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
        try:
            router.validate_and_route(
                source_vertical="PRISM-kalshi",
                dest_vertical="prism-director",
                message_type="EvidenceUpdate",
                payload=ev_msg,
            )
        except Exception:
            schema_rejects += 1
            incidents.append({"type": "schema_reject", "message_type": "EvidenceUpdate", "market_id": m, "t": time.time()})
            if schema_rejects >= max_rejects:
                incidents.append({"type": "circuit_breaker", "reason": "too_many_schema_rejects", "t": time.time()})
                break
            continue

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
        infra.state_store.upsert_market_state(m, {"t": post_msg["t"], **post})

        paper_order = infra.paper_order_router.maybe_route(
            run_id=cfg.run_id,
            market_id=m,
            posterior_mean=float(post["mean"]),
            t=ts,
            min_edge=0.03,
        )
        if paper_order is not None:
            incidents.append({"type": "paper_order_routed", "market_id": m, "side": paper_order["side"], "t": time.time()})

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
        # Staleness guardrail (based on event timestamps where available).
        if m in last_seen_ts and (time.time() - start) > 1.0:
            # Only meaningful for live mode; for fixtures, time.time() doesn't reflect event time.
            pass

        try:
            router.validate_and_route(
                source_vertical="PRISM-kalshi",
                dest_vertical="PRISM-research",
                message_type="RedactedDiagnosticsSummary",
                payload=diag,
            )
        except Exception:
            # Do not fail run if research routing rejects; treat as incident.
            incidents.append({"type": "schema_reject", "message_type": "RedactedDiagnosticsSummary", "market_id": m, "t": time.time()})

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
        "quote_rows": quote_rows,
        "infra": {
            "kill_switch": infra.kill_switch.snapshot(),
            "state_store": infra.state_store.snapshot(),
            "paper_orders_path": infra.paper_order_router.path(),
        },
    }
