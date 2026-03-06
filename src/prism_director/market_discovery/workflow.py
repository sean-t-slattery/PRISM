from __future__ import annotations

import csv
import json
import os
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Dict, List, Mapping, Optional, Tuple

from src.prism_director.boundary.router import redact
from src.prism_kalshi_live.connectors.kalshi_rest import KalshiRestClient


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


@dataclass
class MarketDiscoveryConfig:
    run_id: str
    out_root: str = "runs"
    volume_threshold: float = 500.0
    max_spread: float = 0.25
    min_hours_to_close: float = 48.0
    max_markets: int = 10
    # Kalshi trade API v2 commonly uses /markets under a base like:
    # https://api.elections.kalshi.com/trade-api/v2
    markets_endpoint_path: str = "/markets"


def _safe_float(x: Any) -> Optional[float]:
    try:
        if x is None:
            return None
        return float(x)
    except Exception:
        return None


def _parse_iso8601_z(ts: Any) -> Optional[float]:
    """Parse timestamps like '2026-03-20T03:00:00Z' -> unix seconds."""

    if ts is None:
        return None
    if isinstance(ts, (int, float)):
        return float(ts)
    if not isinstance(ts, str):
        return None
    s = ts.strip()
    try:
        # datetime.fromisoformat doesn't accept Z, so normalize.
        if s.endswith("Z"):
            s = s[:-1] + "+00:00"
        return datetime.fromisoformat(s).timestamp()
    except Exception:
        return None


def _now_ts() -> float:
    return time.time()


def _compute_scores(m: Mapping[str, Any]) -> Dict[str, float]:
    """Compute research metrics and an overall PRISM_RESEARCH_SCORE.

    Scores are in [0,1] where possible; missing values degrade score.
    """

    liq = _safe_float(m.get("liquidity"))
    vol = _safe_float(m.get("volume"))
    bid = _safe_float(m.get("bid"))
    ask = _safe_float(m.get("ask"))
    last = _safe_float(m.get("last_price"))
    close_ts = _safe_float(m.get("close_time"))

    # Liquidity score: saturating
    liquidity_score = 0.0 if liq is None else min(1.0, max(0.0, liq / 1000.0))

    # Spread score: tighter spread => higher. Missing => 0.
    spread = None
    if bid is not None and ask is not None and ask >= bid:
        spread = ask - bid
    spread_score = 0.0 if spread is None else max(0.0, min(1.0, 1.0 - (spread / 0.25)))

    # Volume score: saturating around 2000.
    volume_score = 0.0 if vol is None else min(1.0, max(0.0, vol / 2000.0))

    # Time to expiry score: prefer not-too-soon close; saturate at 7 days.
    tte_s = None
    if close_ts is not None:
        tte_s = max(0.0, close_ts - _now_ts())
    time_to_expiry_score = 0.0 if tte_s is None else min(1.0, max(0.0, tte_s / (7 * 24 * 3600)))

    # Price variability proxy: favor markets not pinned to extremes (near 0 or 1) because evidence mapping is more informative.
    p = last
    if p is not None:
        # normalize cents to probability if needed
        if 1.0 < p <= 100.0:
            p = p / 100.0
        p = max(0.0, min(1.0, p))
    price_variability_score = 0.0 if p is None else float(1.0 - abs(p - 0.5) / 0.5)

    prism_score = (
        0.30 * liquidity_score
        + 0.25 * spread_score
        + 0.25 * volume_score
        + 0.10 * time_to_expiry_score
        + 0.10 * price_variability_score
    )

    return {
        "liquidity_score": liquidity_score,
        "spread_score": spread_score,
        "volume_score": volume_score,
        "time_to_expiry_score": time_to_expiry_score,
        "price_variability_score": price_variability_score,
        "PRISM_RESEARCH_SCORE": prism_score,
    }


def run_kalshi_market_discovery(*, cfg: MarketDiscoveryConfig, rest: Optional[KalshiRestClient] = None) -> List[str]:
    """Discover and rank candidate Kalshi markets.

    Writes artifacts under runs/<run_id>/market_discovery/ and returns selected market ids.

    Guardrails: read-only; no trading.
    """

    if rest is None:
        rest = KalshiRestClient(require_auth=True)
        rest.ensure_auth()

    run_dir = os.path.join(cfg.out_root, cfg.run_id, "market_discovery")
    os.makedirs(run_dir, exist_ok=True)

    # STEP 1 — Fetch active markets (paginated)
    all_markets: List[Dict[str, Any]] = []
    cursor: Optional[str] = None
    page = 0

    while True:
        params: Dict[str, Any] = {"path": cfg.markets_endpoint_path, "status": "open"}
        if cursor:
            params["cursor"] = cursor
        raw = rest.list_markets(params)
        mkts = raw.get("markets") or raw.get("data") or raw.get("results") or []
        if isinstance(mkts, list):
            all_markets.extend([m for m in mkts if isinstance(m, dict)])
        cursor = raw.get("cursor") if isinstance(raw.get("cursor"), str) and raw.get("cursor") else None
        page += 1
        if os.environ.get("KALSHI_DEBUG", "0") == "1":
            print(f"[market_discovery] page={page} markets_in_page={len(mkts) if isinstance(mkts, list) else 'nonlist'} cursor={'yes' if cursor else 'no'}")
        # Safety stop to avoid infinite pagination.
        if not cursor or page >= 25 or len(all_markets) >= 2500:
            break

    raw_path = os.path.join(run_dir, "raw_markets.json")
    with open(raw_path, "w", encoding="utf-8") as f:
        json.dump(redact({"pages": page, "markets": all_markets}), f, indent=2)

    markets = all_markets

    # Normalize fields we care about (best-effort)
    def _pick(d: Mapping[str, Any], keys: List[str]) -> Any:
        for k in keys:
            if k in d and d.get(k) is not None:
                return d.get(k)
        return None

    normalized: List[Dict[str, Any]] = []
    for m in markets:
        if not isinstance(m, dict):
            continue
        normalized.append(
            {
                "market_id": _pick(m, ["market_id", "id", "ticker"]),
                "title": _pick(m, ["title", "name"]),
                "category": _pick(m, ["category", "event_type"]),
                "open_time": _pick(m, ["open_time", "open_ts"]),
                "close_time": _pick(m, ["close_time", "close_ts", "expiration_ts", "expiration_time"]),
                "liquidity": _pick(m, ["liquidity", "liquidity_score", "liquidity_dollars"]),
                # Prefer 24h volume if available; fall back to open_interest as a tradable-activity proxy.
                "volume": _pick(m, ["volume_24h", "volume", "trade_volume", "open_interest", "open_interest_fp"]),
                # Important: numeric 0 is a valid value; do not use `or` chaining.
                "bid": _pick(m, ["bid", "yes_bid", "best_bid"]),
                "ask": _pick(m, ["ask", "yes_ask", "best_ask"]),
                "last_price": _pick(m, ["last_price", "last", "price"]),
                "event_ticker": _pick(m, ["event_ticker", "event", "series_ticker"]),
                "status": m.get("status"),
            }
        )

    # STEP 2 — Basic filters (with adaptive volume threshold if needed)
    now = _now_ts()
    min_close_ts = now + cfg.min_hours_to_close * 3600.0

    def _apply_filters(volume_threshold: float) -> List[Dict[str, Any]]:
        filtered: List[Dict[str, Any]] = []
        for m in normalized:
            mid = m.get("market_id")
            if not mid:
                continue

            close_ts = _parse_iso8601_z(m.get("close_time"))
            if close_ts is None or close_ts < min_close_ts:
                continue

            vol = _safe_float(m.get("volume"))
            if vol is None or vol < volume_threshold:
                continue

            bid = _safe_float(m.get("bid"))
            ask = _safe_float(m.get("ask"))
            last = _safe_float(m.get("last_price"))
            if bid is None or ask is None or last is None:
                continue

            # normalize cents to [0,1]
            if bid > 1.0 and bid <= 100.0:
                bid = bid / 100.0
            if ask > 1.0 and ask <= 100.0:
                ask = ask / 100.0
            if last > 1.0 and last <= 100.0:
                last = last / 100.0

            if not (0.0 <= bid <= 1.0 and 0.0 <= ask <= 1.0 and 0.0 <= last <= 1.0):
                continue

            spread = ask - bid
            if spread < 0 or spread > cfg.max_spread:
                continue

            status = (m.get("status") or "open").lower()
            if status not in {"open", "active"}:
                continue

            mm = dict(m)
            mm["bid"] = bid
            mm["ask"] = ask
            mm["last_price"] = last
            mm["spread"] = spread
            filtered.append(mm)
        return filtered

    thresholds = [float(cfg.volume_threshold), 100.0, 50.0, 10.0, 0.0]
    used_threshold = float(cfg.volume_threshold)
    filtered: List[Dict[str, Any]] = []
    for thr in thresholds:
        filtered = _apply_filters(thr)
        used_threshold = thr
        if len(filtered) >= 5:
            break

    if os.environ.get("KALSHI_DEBUG", "0") == "1":
        print(f"[market_discovery] filtered_markets={len(filtered)} used_volume_threshold={used_threshold}")

    filtered_path = os.path.join(run_dir, "filtered_markets.json")
    with open(filtered_path, "w", encoding="utf-8") as f:
        json.dump({"used_volume_threshold": used_threshold, "markets": redact(filtered)}, f, indent=2)

    # STEP 3 — Compute research metrics
    scored: List[Dict[str, Any]] = []
    for m in filtered:
        scores = _compute_scores(m)
        scored.append({**m, **scores, "used_volume_threshold": used_threshold})

    scored.sort(key=lambda r: float(r.get("PRISM_RESEARCH_SCORE", 0.0)), reverse=True)

    scores_path = os.path.join(run_dir, "market_scores.csv")
    fieldnames = [
        "market_id",
        "title",
        "category",
        "event_ticker",
        "close_time",
        "liquidity",
        "volume",
        "bid",
        "ask",
        "last_price",
        "spread",
        "liquidity_score",
        "spread_score",
        "volume_score",
        "time_to_expiry_score",
        "price_variability_score",
        "PRISM_RESEARCH_SCORE",
    ]

    with open(scores_path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for r in scored:
            w.writerow({k: r.get(k) for k in fieldnames})

    # STEP 4 — Select candidates
    #  (a) top-K overall (requested)
    selected_overall = scored[: cfg.max_markets]
    selected_overall_ids = [str(m.get("market_id")) for m in selected_overall if m.get("market_id")]

    #  (b) top-N per category (for diversification diagnostics)
    def _bucket(m: Mapping[str, Any]) -> str:
        # Keep it simple: category if present, else infer from ticker prefix.
        cat = m.get("category")
        if isinstance(cat, str) and cat.strip():
            return cat.strip()
        mid = str(m.get("market_id") or "")
        if mid.startswith("KXMVECROSSCATEGORY"):
            return "multivariate_cross_category"
        if mid.startswith("KXMVE"):
            return "multivariate"
        return "uncategorized"

    per_cat_n = int(os.environ.get("PRISM_DISCOVERY_TOPN_PER_CATEGORY", "3"))
    per_category: Dict[str, List[Dict[str, Any]]] = {}
    for m in scored:
        b = _bucket(m)
        per_category.setdefault(b, [])
        if len(per_category[b]) < per_cat_n:
            per_category[b].append(m)

    selected_per_category_ids = {
        k: [str(x.get("market_id")) for x in v if x.get("market_id")] for k, v in per_category.items()
    }

    selected_path = os.path.join(run_dir, "selected_markets.json")
    with open(selected_path, "w", encoding="utf-8") as f:
        json.dump(
            {
                "run_id": cfg.run_id,
                "selection_policy": {
                    "overall": "top_k_overall",
                    "per_category": f"top_{per_cat_n}_per_category",
                },
                "selected_market_ids": selected_overall_ids,
                "selected_overall": redact(selected_overall),
                "selected_per_category_ids": selected_per_category_ids,
            },
            f,
            indent=2,
        )

    # Also write a score spec for reproducibility.
    score_spec_path = os.path.join(run_dir, "DISCOVERY_SCORE_SPEC.md")
    with open(score_spec_path, "w", encoding="utf-8") as f:
        f.write("# DISCOVERY_SCORE_SPEC (KALSHI_MARKET_DISCOVERY_AND_SELECTION)\n\n")
        f.write(f"Run ID: {cfg.run_id}\n\n")
        f.write("## Endpoint\n\n")
        f.write(f"- base_url: from KALSHI_BASE_URL (default: https://api.elections.kalshi.com/trade-api/v2)\n")
        f.write(f"- path: {cfg.markets_endpoint_path} (default /markets)\n\n")
        f.write("## Filtering\n\n")
        f.write(f"- status: open/active\n")
        f.write(f"- min_hours_to_close: {cfg.min_hours_to_close}\n")
        f.write(f"- max_spread: {cfg.max_spread}\n")
        f.write(f"- volume_threshold_requested: {cfg.volume_threshold}\n")
        f.write(f"- volume_threshold_used: {used_threshold}\n")
        f.write("\nNotes:\n- Prices are normalized to probability scale in [0,1] if provided in cents.\n")
        f.write("- Volume may fall back to open_interest if volume fields are zero/missing.\n\n")
        f.write("## Scoring\n\n")
        f.write("PRISM_RESEARCH_SCORE = 0.30*liquidity_score + 0.25*spread_score + 0.25*volume_score + 0.10*time_to_expiry_score + 0.10*price_variability_score\n\n")
        f.write("Each component is scaled to approximately [0,1] with saturating transforms.\n\n")
        f.write("## Selection\n\n")
        f.write(f"- policy: top_k_overall\n- k: {cfg.max_markets}\n")
        f.write("- multivariate/cross-category markets are allowed and may appear in the top-k based on score.\n")

    # STEP 5 — Generate documentation
    report_path = os.path.join(run_dir, "DISCOVERY_REPORT.md")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(f"# Kalshi Market Discovery Report\n\n")
        f.write(f"- Run ID: {cfg.run_id}\n")
        f.write(f"- Created: {_utc_now_iso()}\n")
        f.write(f"- Workflow: KALSHI_MARKET_DISCOVERY_AND_SELECTION\n\n")
        f.write("## Summary\n\n")
        f.write(f"- Total markets retrieved: {len(normalized)}\n")
        f.write(f"- Markets after filtering: {len(filtered)}\n")
        f.write(f"- Selected markets (top overall): {len(selected_overall_ids)}\n")
        f.write(f"- Selected markets (per-category bucket lists): {sum(len(v) for v in selected_per_category_ids.values())}\n\n")
        f.write("## Thresholds\n\n")
        f.write(f"- min_hours_to_close: {cfg.min_hours_to_close}\n")
        f.write(f"- volume_threshold (requested): {cfg.volume_threshold}\n")
        f.write(f"- volume_threshold (used): {used_threshold}\n")
        f.write(f"- max_spread: {cfg.max_spread}\n\n")
        f.write("## Scoring methodology\n\n")
        f.write(
            "PRISM_RESEARCH_SCORE is a weighted sum of: liquidity, spread tightness, volume, time-to-expiry, and a price-extremes penalty.\n\n"
        )
        f.write("## Selected markets (top ranked)\n\n")
        f.write("| rank | market_id | score | bid | ask | volume | close_time | title |\n")
        f.write("|---:|---|---:|---:|---:|---:|---:|---|\n")
        for i, m in enumerate(selected_overall, start=1):
            f.write(
                f"| {i} | {m.get('market_id')} | {m.get('PRISM_RESEARCH_SCORE'):.3f} | {m.get('bid')} | {m.get('ask')} | {m.get('volume')} | {m.get('close_time')} | {m.get('title','') or ''} |\n"
            )
        f.write("\n")

    # Validation: selected >= 5 markets
    selected_ids = list(selected_overall_ids)
    if len(selected_ids) < 5:
        raise RuntimeError(f"Market discovery produced too few candidates: {len(selected_ids)}")

    # Validation: required score spec artifact exists
    if not os.path.exists(score_spec_path):
        raise RuntimeError("DISCOVERY_SCORE_SPEC.md missing")

    return selected_ids
