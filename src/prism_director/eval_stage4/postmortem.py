from __future__ import annotations

import csv
import json
import os
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Dict, List, Mapping, Optional, Tuple

import numpy as np
import pandas as pd


@dataclass
class Stage4Config:
    run_id: str
    runs_root: str = "runs"


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _read_json(path: str) -> Dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def _read_jsonl(path: str) -> List[Dict[str, Any]]:
    out = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            out.append(json.loads(line))
    return out


def _read_csv(path: str) -> pd.DataFrame:
    return pd.read_csv(path)


def build_stage4_artifacts(cfg: Stage4Config) -> str:
    """Generate Stage 4 evaluation artifacts from a completed Stage 3 run.

    Writes to:
      runs/<run_id>/stage4/
        POSTMORTEM_ANALYSIS.md
        CALIBRATION_AND_STABILITY_TABLES.csv
        WORKFLOW_IMPROVEMENT_PROPOSALS.json
    """

    run_root = os.path.join(cfg.runs_root, cfg.run_id)
    live_dir = os.path.join(run_root, "live_kalshi")
    out_dir = os.path.join(run_root, "stage4")
    os.makedirs(out_dir, exist_ok=True)

    summary = _read_json(os.path.join(live_dir, "summary.json"))
    metrics = _read_csv(os.path.join(live_dir, "metrics_aggregated.csv"))
    incidents = _read_jsonl(os.path.join(live_dir, "incidents.jsonl"))

    markets = summary.get("markets", [])

    # Posterior last state per market
    rows = []
    for mid in markets:
        ts_path = os.path.join(live_dir, "markets", mid, "posterior_timeseries.csv")
        if not os.path.exists(ts_path):
            continue
        df = pd.read_csv(ts_path)
        if df.empty:
            continue
        last = df.iloc[-1]
        rows.append(
            {
                "market_id": mid,
                "t_last": float(last.get("t", np.nan)),
                "alpha_last": float(last.get("alpha", np.nan)),
                "beta_last": float(last.get("beta", np.nan)),
                "mean_last": float(last.get("mean", np.nan)),
                "var_last": float(last.get("var", np.nan)),
                "n_updates": int(df.shape[0]),
            }
        )

    post_df = pd.DataFrame(rows)

    # Stability proxies
    if not post_df.empty:
        post_df["var_rank"] = post_df["var_last"].rank(ascending=True, method="min")

    # Metrics aggregation
    mdf = metrics.copy()
    if "market_id" in mdf.columns:
        # Ensure numeric latency
        if "latency_ms" in mdf.columns:
            mdf["latency_ms"] = pd.to_numeric(mdf["latency_ms"], errors="coerce")
        mdf = mdf.dropna(subset=["latency_ms"]) if "latency_ms" in mdf.columns else mdf

        def _p95(x: pd.Series) -> float:
            arr = pd.to_numeric(x, errors="coerce").dropna().to_numpy()
            return float(np.percentile(arr, 95)) if arr.size else float("nan")

        m_agg = (
            mdf.groupby("market_id")
            .agg(latency_ms_mean=("latency_ms", "mean"), latency_ms_p95=("latency_ms", _p95))
            .reset_index()
        )
    else:
        m_agg = pd.DataFrame([])

    # Incidents summary
    incident_types = {}
    for inc in incidents:
        it = str(inc.get("type", "unknown"))
        incident_types[it] = incident_types.get(it, 0) + 1

    # Join tables
    tbl = post_df.merge(m_agg, on="market_id", how="left") if not post_df.empty else post_df

    tables_path = os.path.join(out_dir, "CALIBRATION_AND_STABILITY_TABLES.csv")
    tbl.to_csv(tables_path, index=False)

    # Improvement proposals (minimal JSON)
    proposals = {
        "run_id": cfg.run_id,
        "created_at": _utc_now_iso(),
        "proposals": [
            {
                "id": "proposal_add_schema_stats",
                "title": "Add discovery schema_stats.json artifact",
                "motivation": "Improve auditability of market discovery field coverage and API drift.",
                "risk": "low",
            },
            {
                "id": "proposal_add_orderbook_snapshots",
                "title": "Persist best-bid/ask snapshots during live runs",
                "motivation": "Enable microstructure-aware evaluation and strategy backtests (still read-only).",
                "risk": "low",
            },
        ],
    }
    proposals_path = os.path.join(out_dir, "WORKFLOW_IMPROVEMENT_PROPOSALS.json")
    with open(proposals_path, "w", encoding="utf-8") as f:
        json.dump(proposals, f, indent=2)

    # Postmortem markdown
    postmortem_path = os.path.join(out_dir, "POSTMORTEM_ANALYSIS.md")
    with open(postmortem_path, "w", encoding="utf-8") as f:
        f.write("# Stage 4 — Postmortem Analysis\n\n")
        f.write(f"- run_id: {cfg.run_id}\n")
        f.write(f"- created_at: {_utc_now_iso()}\n\n")
        f.write("## Summary\n\n")
        f.write(f"- markets: {len(markets)}\n")
        f.write(f"- metric_rows: {len(metrics)}\n")
        f.write(f"- incidents: {len(incidents)}\n\n")
        f.write("## Incident breakdown\n\n")
        for k, v in sorted(incident_types.items(), key=lambda kv: (-kv[1], kv[0])):
            f.write(f"- {k}: {v}\n")
        f.write("\n## Notes\n\n")
        f.write("This is an offline (research-safe) analysis of run artifacts only. No live API calls were made.\n")

    return out_dir
