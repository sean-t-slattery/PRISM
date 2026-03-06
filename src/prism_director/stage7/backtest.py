from __future__ import annotations

import json
import os
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd


@dataclass
class Stage7Config:
    stage3_run_id: str
    runs_root: str = "runs"
    threshold: float = 0.05
    fee_per_contract: float = 0.00


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def run_stage7_backtest(*, cfg: Stage7Config) -> str:
    """Stage 7: posterior-signal -> simulated strategy backtest (NO live trading).

    Uses only run artifacts:
    - Stage 6 labels: runs/<run_id>/stage6/RESOLVED_MARKET_LABELS.csv
    - Stage 6 scoring: runs/<run_id>/stage6/BENCHMARK_COMPARISON_TABLES.csv

    Writes to:
      runs/<stage3_run_id>/stage7/
        POSTERIOR_SIGNAL_TRADING_RESEARCH.md
        BACKTEST_RESULTS.csv
        STRATEGY_COMPARISON_TABLES.csv
        ROBUSTNESS_CHECKS.md
        PROOF_OF_PROPERTIES_AND_LIMITATIONS.md

    NOTE: This is a research simulation. Execution price assumptions are explicitly documented.
    """

    run_root = os.path.join(cfg.runs_root, cfg.stage3_run_id)
    stage6_dir = os.path.join(run_root, "stage6")
    out_dir = os.path.join(run_root, "stage7")
    os.makedirs(out_dir, exist_ok=True)

    labels_path = os.path.join(stage6_dir, "RESOLVED_MARKET_LABELS.csv")
    score_path = os.path.join(stage6_dir, "BENCHMARK_COMPARISON_TABLES.csv")

    if not os.path.exists(score_path):
        raise RuntimeError("Stage 6 scoring is required before Stage 7")

    sdf = pd.read_csv(score_path)
    if sdf.empty:
        raise RuntimeError("No labeled markets available for backtest yet")

    # Strategy: thresholded directional bet using final posterior mean.
    # Entry price model:
    #   - preferred: best quote from orderbook_best_quotes.jsonl (YES ask / NO ask proxy)
    #   - fallback: implied from p_final.
    thr = float(cfg.threshold)
    fee = float(cfg.fee_per_contract)

    def decide(p: float) -> str:
        if p >= 0.5 + thr:
            return "YES"
        if p <= 0.5 - thr:
            return "NO"
        return "HOLD"

    # Load quote snapshots if available (latest per market).
    quote_path = os.path.join(run_root, "live_kalshi", "orderbook_best_quotes.jsonl")
    latest_quote: Dict[str, Dict[str, Any]] = {}
    if os.path.exists(quote_path):
        with open(quote_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    q = json.loads(line)
                except Exception:
                    continue
                mid = str(q.get("market_id", ""))
                if not mid:
                    continue
                latest_quote[mid] = q

    rows: List[Dict[str, Any]] = []
    for _, r in sdf.iterrows():
        mid = str(r.get("market_id"))
        y = int(r.get("y"))
        p = float(r.get("p_final"))
        action = decide(p)
        if action == "HOLD":
            continue

        q = latest_quote.get(mid, {})
        best_bid = q.get("best_bid")
        best_ask = q.get("best_ask")

        if action == "YES":
            # buy YES at ask if available, else fallback to p_final
            entry = float(best_ask) if isinstance(best_ask, (int, float)) else p
            payout = 1.0 if y == 1 else 0.0
        else:
            # buy NO at implied NO ask ~= 1 - YES bid if available, else fallback
            if isinstance(best_bid, (int, float)):
                entry = 1.0 - float(best_bid)
            else:
                entry = 1.0 - p
            payout = 1.0 if y == 0 else 0.0

        # clip entry to [0,1] for safety
        entry = max(0.0, min(1.0, float(entry)))
        pnl = payout - entry - fee
        rows.append(
            {
                "market_id": mid,
                "y": y,
                "p_final": p,
                "action": action,
                "entry_price_assumed": entry,
                "payout": payout,
                "fee": fee,
                "pnl": pnl,
            }
        )

    backtest = pd.DataFrame(rows)
    backtest_path = os.path.join(out_dir, "BACKTEST_RESULTS.csv")
    backtest.to_csv(backtest_path, index=False)

    # Comparison table (aggregate)
    n_trades = int(backtest.shape[0])
    pnl_sum = float(backtest["pnl"].sum()) if n_trades else 0.0
    pnl_mean = float(backtest["pnl"].mean()) if n_trades else 0.0
    hit_rate = float((backtest["pnl"] > 0).mean()) if n_trades else float("nan")

    comp = pd.DataFrame(
        [
            {
                "strategy": f"threshold_dir_{thr:.2f}",
                "n_trades": n_trades,
                "pnl_sum": pnl_sum,
                "pnl_mean": pnl_mean,
                "hit_rate": hit_rate,
                "fee_per_contract": fee,
            }
        ]
    )
    comp_path = os.path.join(out_dir, "STRATEGY_COMPARISON_TABLES.csv")
    comp.to_csv(comp_path, index=False)

    # Write playbook-style docs (concise, honest limitations)
    research_md = os.path.join(out_dir, "POSTERIOR_SIGNAL_TRADING_RESEARCH.md")
    with open(research_md, "w", encoding="utf-8") as f:
        f.write("# Stage 7 — Posterior-signal trading research (simulation-only)\n\n")
        f.write(f"- stage3_run_id: {cfg.stage3_run_id}\n")
        f.write(f"- created_at: {_utc_now_iso()}\n\n")
        f.write("## Scope and hard constraints\n\n")
        f.write("- No live trading. No order placement. Research/backtest only.\n")
        f.write("- Uses only resolved labels and PRISM posterior outputs.\n\n")
        f.write("## Strategy tested\n\n")
        f.write(f"Directional threshold strategy with threshold={thr:.2f}:\n")
        f.write("- Buy YES if p_final >= 0.5+thr\n")
        f.write("- Buy NO  if p_final <= 0.5-thr\n")
        f.write("- Otherwise HOLD\n\n")
        f.write("### Execution model (explicit assumption)\n\n")
        f.write("This backtest assumes entry price equals the model-implied probability (YES: p_final; NO: 1-p_final),")
        f.write(" minus a per-contract fee. This is not a microstructure fill model; it is a self-consistent proxy\n")
        f.write(" used to test whether posterior direction correlates with realized outcomes.\n\n")
        f.write("## Results\n\n")
        f.write(comp.to_csv(index=False))

    with open(os.path.join(out_dir, "ROBUSTNESS_CHECKS.md"), "w", encoding="utf-8") as f:
        f.write("# Robustness checks (Stage 7)\n\n")
        f.write("Planned next checks (not yet implemented):\n")
        f.write("- vary threshold grid\n- add spread/slippage model from orderbook snapshots\n- time-of-decision sensitivity using posterior path, not final posterior\n")

    with open(os.path.join(out_dir, "PROOF_OF_PROPERTIES_AND_LIMITATIONS.md"), "w", encoding="utf-8") as f:
        f.write("# Properties and limitations (Stage 7)\n\n")
        f.write("## Desirable properties\n\n")
        f.write("- Strategy is monotone in posterior mean (higher mean => more likely YES action).\n")
        f.write("- Risk is bounded per contract by construction (payout in [0,1]).\n\n")
        f.write("## Limitations\n\n")
        f.write("- Entry prices are assumed from model outputs, not real quotes.\n")
        f.write("- No slippage/spread/latency modeling yet (requires additional microstructure artifacts).\n")
        f.write("- Uses final posterior only; a real strategy would use time-indexed signals.\n")

    return out_dir
