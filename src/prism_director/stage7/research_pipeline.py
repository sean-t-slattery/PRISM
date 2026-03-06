from __future__ import annotations

import json
import os
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd


@dataclass
class Stage7ResearchConfig:
    stage3_run_id: str
    runs_root: str = "runs"
    thresholds: Tuple[float, ...] = (0.02, 0.05, 0.10)
    fee_per_contract: float = 0.01
    max_slippage: float = 0.00  # additive penalty on entry price


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _load_latest_quotes(path: str) -> Dict[str, Dict[str, Any]]:
    latest: Dict[str, Dict[str, Any]] = {}
    if not os.path.exists(path):
        return latest
    with open(path, "r", encoding="utf-8") as f:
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
            latest[mid] = q
    return latest


def _decide(p: float, thr: float) -> str:
    if p >= 0.5 + thr:
        return "YES"
    if p <= 0.5 - thr:
        return "NO"
    return "HOLD"


def _entry_price(action: str, p_final: float, quote: Dict[str, Any], slippage: float) -> float:
    best_bid = quote.get("best_bid")
    best_ask = quote.get("best_ask")
    if action == "YES":
        entry = float(best_ask) if isinstance(best_ask, (int, float)) else float(p_final)
        entry = entry + slippage
    elif action == "NO":
        if isinstance(best_bid, (int, float)):
            entry = 1.0 - float(best_bid)
        else:
            entry = 1.0 - float(p_final)
        entry = entry + slippage
    else:
        entry = float("nan")

    return max(0.0, min(1.0, float(entry)))


def run_stage7_trading_research(cfg: Stage7ResearchConfig) -> str:
    """Stage 7: comprehensive backtest + playbook artifacts.

    Uses:
      - runs/<run_id>/stage6/BENCHMARK_COMPARISON_TABLES.csv (p_final + labels)
      - optional: runs/<run_id>/live_kalshi/orderbook_best_quotes.jsonl

    Writes:
      runs/<run_id>/stage7_research/
        BACKTEST_RESULTS.csv
        STRATEGY_COMPARISON_TABLES.csv
        ROBUSTNESS_CHECKS.md
        POSTERIOR_SIGNAL_TRADING_RESEARCH.md
        PROOF_OF_PROPERTIES_AND_LIMITATIONS.md
    """

    run_root = os.path.join(cfg.runs_root, cfg.stage3_run_id)
    stage6_dir = os.path.join(run_root, "stage6")
    out_dir = os.path.join(run_root, "stage7_research")
    os.makedirs(out_dir, exist_ok=True)

    score_path = os.path.join(stage6_dir, "BENCHMARK_COMPARISON_TABLES.csv")
    if not os.path.exists(score_path):
        raise RuntimeError("Stage 6 scoring is required before Stage 7 research")

    sdf = pd.read_csv(score_path)
    if sdf.empty:
        raise RuntimeError("No labeled markets available for Stage 7 research yet")

    quotes = _load_latest_quotes(os.path.join(run_root, "live_kalshi", "orderbook_best_quotes.jsonl"))

    fee = float(cfg.fee_per_contract)
    slip = float(cfg.max_slippage)

    trade_rows: List[Dict[str, Any]] = []
    strat_rows: List[Dict[str, Any]] = []

    for thr in cfg.thresholds:
        thr = float(thr)
        rows = []
        for _, r in sdf.iterrows():
            mid = str(r.get("market_id"))
            y = int(r.get("y"))
            p = float(r.get("p_final"))
            action = _decide(p, thr)
            if action == "HOLD":
                continue
            q = quotes.get(mid, {})
            entry = _entry_price(action, p, q, slippage=slip)
            payout = 1.0 if ((action == "YES" and y == 1) or (action == "NO" and y == 0)) else 0.0
            pnl = payout - entry - fee
            rows.append(
                {
                    "strategy": f"threshold_dir_{thr:.2f}",
                    "market_id": mid,
                    "y": y,
                    "p_final": p,
                    "action": action,
                    "entry_price": entry,
                    "fee": fee,
                    "slippage": slip,
                    "payout": payout,
                    "pnl": pnl,
                    "used_quotes": bool(q),
                }
            )

        df = pd.DataFrame(rows)
        if df.empty:
            strat_rows.append(
                {
                    "strategy": f"threshold_dir_{thr:.2f}",
                    "n_trades": 0,
                    "pnl_sum": 0.0,
                    "pnl_mean": float("nan"),
                    "hit_rate": float("nan"),
                    "used_quotes_any": False,
                }
            )
            continue

        trade_rows.extend(rows)
        strat_rows.append(
            {
                "strategy": f"threshold_dir_{thr:.2f}",
                "n_trades": int(df.shape[0]),
                "pnl_sum": float(df["pnl"].sum()),
                "pnl_mean": float(df["pnl"].mean()),
                "hit_rate": float((df["pnl"] > 0).mean()),
                "used_quotes_any": bool(df["used_quotes"].any()),
            }
        )

    bt = pd.DataFrame(trade_rows)
    bt_path = os.path.join(out_dir, "BACKTEST_RESULTS.csv")
    bt.to_csv(bt_path, index=False)

    comp = pd.DataFrame(strat_rows).sort_values("pnl_sum", ascending=False)
    comp_path = os.path.join(out_dir, "STRATEGY_COMPARISON_TABLES.csv")
    comp.to_csv(comp_path, index=False)

    # Robustness narrative (honest, no guarantees)
    best = comp.iloc[0].to_dict() if not comp.empty else {}

    with open(os.path.join(out_dir, "ROBUSTNESS_CHECKS.md"), "w", encoding="utf-8") as f:
        f.write("# Stage 7 — Robustness checks\n\n")
        f.write(f"- created_at: {_utc_now_iso()}\n")
        f.write(f"- thresholds_grid: {list(cfg.thresholds)}\n")
        f.write(f"- fee_per_contract: {fee}\n")
        f.write(f"- slippage: {slip}\n\n")
        f.write("Planned next checks:\n")
        f.write("- threshold grid expansion\n")
        f.write("- spread-based entry gating (skip if spread too wide)\n")
        f.write("- time-indexed posterior signal (not just final posterior)\n")
        f.write("- bootstrapped confidence intervals over PnL\n")

    with open(os.path.join(out_dir, "PROOF_OF_PROPERTIES_AND_LIMITATIONS.md"), "w", encoding="utf-8") as f:
        f.write("# Stage 7 — Properties and limitations\n\n")
        f.write("## What we can prove (mechanically)\n\n")
        f.write("- No-trade safety: this workflow does not place orders; it uses artifacts only.\n")
        f.write("- Bounded per-contract PnL given entry in [0,1] and payout in {0,1}.\n\n")
        f.write("## What we cannot prove from this dataset\n\n")
        f.write("- We cannot prove true tradable profitability without a realistic execution model (spread, slippage, fills, latency).\n")
        f.write("- Observed-window profitability (if any) may not generalize; sample size is small.\n")

    with open(os.path.join(out_dir, "POSTERIOR_SIGNAL_TRADING_RESEARCH.md"), "w", encoding="utf-8") as f:
        f.write("# Stage 7 — Posterior-signal trading research (backtest only)\n\n")
        f.write(f"- stage3_run_id: {cfg.stage3_run_id}\n")
        f.write(f"- created_at: {_utc_now_iso()}\n\n")
        f.write("## Hypotheses\n\n")
        f.write("H1: Posterior mean direction (p_final) contains predictive signal correlated with eventual resolution.\n")
        f.write("H2: Thresholding away near-0.5 markets improves signal-to-noise.\n\n")
        f.write("## Backtest design\n\n")
        f.write("- Unit sizing: 1 contract per trade\n")
        f.write("- Entry price: best quotes if available; else p_final-derived fallback\n")
        f.write(f"- Fee: {fee} per contract\n")
        f.write(f"- Slippage penalty: {slip}\n\n")
        f.write("## Results (strategy comparison table)\n\n")
        f.write(comp.to_csv(index=False))
        f.write("\n\n## Best observed strategy (by pnl_sum)\n\n")
        f.write(json.dumps(best, indent=2))

    # Trading playbook (single markdown; PDF handled by reporting module)
    playbook_path = os.path.join(out_dir, "TRADING_PLAYBOOK.md")
    with open(playbook_path, "w", encoding="utf-8") as f:
        f.write("# Trading Playbook (research-only, no execution)\n\n")
        f.write("This playbook describes how to translate PRISM posterior signals into simulated trades for research backtests.\n\n")
        f.write("## Entry/exit rules\n\n")
        f.write("- Enter YES when p >= 0.5+thr; enter NO when p <= 0.5-thr.\n")
        f.write("- Exit at resolution for this simplified study.\n\n")
        f.write("## Risk and constraints\n\n")
        f.write("- No live trading permitted.\n")
        f.write("- Enforce spread filters and latency limits in future upgrades.\n")

    return out_dir
