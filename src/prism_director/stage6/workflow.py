from __future__ import annotations

import csv
import json
import os
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

from src.prism_kalshi_live.connectors.kalshi_rest import KalshiRestClient


@dataclass
class Stage6Config:
    stage3_run_id: str
    runs_root: str = "runs"


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _parse_iso(z: str) -> datetime:
    return datetime.fromisoformat(z.replace("Z", "+00:00"))


def run_stage6_resolution_and_scoring(*, cfg: Stage6Config) -> str:
    """Stage 6: attach resolved-market truth labels and compute delayed scoring tables.

    Writes to:
      runs/<stage3_run_id>/stage6/
        RESOLVED_MARKET_LABELS.csv
        BENCHMARK_COMPARISON_TABLES.csv
        DELAYED_SCORING_REPORT.md

    Read-only: queries market metadata only.
    """

    run_root = os.path.join(cfg.runs_root, cfg.stage3_run_id)
    live_dir = os.path.join(run_root, "live_kalshi")
    out_dir = os.path.join(run_root, "stage6")
    os.makedirs(out_dir, exist_ok=True)

    summary = json.load(open(os.path.join(live_dir, "summary.json"), "r", encoding="utf-8"))
    market_ids = summary.get("markets", [])

    rest = KalshiRestClient(require_auth=True)
    rest.ensure_auth()

    labels: List[Dict[str, Any]] = []
    for mid in market_ids:
        data = rest._request_json(f"/markets/{mid}", params=None)
        m = data.get("market", data)
        status = str(m.get("status", "")).lower()
        close_time = m.get("close_time") or m.get("expiration_time")
        result = m.get("result") or m.get("settlement") or m.get("outcome")
        # Normalize label
        y = None
        if isinstance(result, str):
            r = result.strip().lower()
            if r in {"yes", "true", "y"}:
                y = 1
            elif r in {"no", "false", "n"}:
                y = 0
        labels.append(
            {
                "market_id": mid,
                "status": status,
                "close_time": close_time,
                "resolved_label": y,
                "raw_result": (str(result) if result is not None else ""),
            }
        )

    labels_path = os.path.join(out_dir, "RESOLVED_MARKET_LABELS.csv")
    pd.DataFrame(labels).to_csv(labels_path, index=False)

    # Delayed scoring: compare final posterior mean to resolved label where available.
    rows = []
    for row in labels:
        if row["resolved_label"] is None:
            continue
        mid = row["market_id"]
        ts_path = os.path.join(live_dir, "markets", mid, "posterior_timeseries.csv")
        if not os.path.exists(ts_path):
            continue
        df = pd.read_csv(ts_path)
        if df.empty:
            continue
        p = float(pd.to_numeric(df.iloc[-1].get("mean"), errors="coerce"))
        y = int(row["resolved_label"])
        # brier
        brier = (p - y) ** 2
        # log loss (clipped)
        eps = 1e-6
        p2 = min(1 - eps, max(eps, p))
        logloss = -(y * np.log(p2) + (1 - y) * np.log(1 - p2))
        rows.append({"market_id": mid, "y": y, "p_final": p, "brier": brier, "logloss": logloss})

    scoring_path = os.path.join(out_dir, "BENCHMARK_COMPARISON_TABLES.csv")
    sdf = pd.DataFrame(rows)
    sdf.to_csv(scoring_path, index=False)

    # Report
    report_path = os.path.join(out_dir, "DELAYED_SCORING_REPORT.md")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("# Stage 6 — Resolved-market truth and delayed scoring\n\n")
        f.write(f"- stage3_run_id: {cfg.stage3_run_id}\n")
        f.write(f"- created_at: {_utc_now_iso()}\n\n")
        f.write(f"- markets_total: {len(market_ids)}\n")
        resolved_n = sum(1 for r in labels if r["resolved_label"] is not None)
        f.write(f"- markets_resolved_with_label: {resolved_n}\n\n")
        if not sdf.empty:
            f.write("## Aggregate scores\n\n")
            f.write(f"- brier_mean: {float(sdf['brier'].mean()):.4f}\n")
            f.write(f"- logloss_mean: {float(sdf['logloss'].mean()):.4f}\n")
        else:
            f.write("No resolved labels with posterior data available yet.\n")

    return out_dir
