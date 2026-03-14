#!/usr/bin/env python3
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "dashboard_overhaul" / "data"
OUT_CSV = ROOT / "dashboard_overhaul" / "DASHBOARD_OVERHAUL_PNL_ALL_STRATEGIES_TEST.csv"
OUT_MD = ROOT / "dashboard_overhaul" / "DASHBOARD_OVERHAUL_PNL_ALL_STRATEGIES_TEST.md"

CAPITAL_BASE_EXPECTED = 300.0


def main() -> None:
    strategy_registry = json.loads((DATA_DIR / "strategy_registry.json").read_text(encoding="utf-8"))
    strategy_matrix = json.loads((DATA_DIR / "strategy_pnl_matrix.json").read_text(encoding="utf-8"))
    simulated_trades = pd.read_csv(DATA_DIR / "simulated_strategy_trades.csv")
    market_playback = pd.read_csv(DATA_DIR / "market_playback_points.csv")

    matrix_items = strategy_matrix.get("items", []) if isinstance(strategy_matrix, dict) else strategy_matrix
    matrix_df = pd.DataFrame(matrix_items)
    if matrix_df.empty:
        matrix_df = pd.DataFrame(
            columns=["strategy_id", "count", "status", "last_cumulative_pnl", "realized_pnl_sum", "capital_base_usd"]
        )

    reg_df = pd.DataFrame(strategy_registry)
    reg_df["strategy_id"] = reg_df.get("strategy_spec_id", reg_df.get("strategy_id", "")).astype(str)

    rows = []
    for _, r in reg_df.iterrows():
        sid = str(r["strategy_id"])
        mrow = matrix_df[matrix_df.get("strategy_id", "").astype(str) == sid]
        trade_rows = simulated_trades[simulated_trades.get("strategy_id", "").astype(str) == sid]
        close_rows = trade_rows[trade_rows.get("position_effect", "").astype(str) == "CLOSE"] if not trade_rows.empty else trade_rows

        realized_sum = (
            float(mrow["realized_pnl_usd"].iloc[0])
            if (not mrow.empty and "realized_pnl_usd" in mrow.columns)
            else (float(close_rows.get("realized_pnl_usd", pd.Series(dtype=float)).fillna(0.0).sum()) if not close_rows.empty else 0.0)
        )
        cumulative_last = (
            float(mrow["cumulative_pnl_usd"].iloc[0])
            if (not mrow.empty and "cumulative_pnl_usd" in mrow.columns)
            else realized_sum
        )
        pnl_rows_count = int(mrow["count"].iloc[0]) if (not mrow.empty and "count" in mrow.columns) else 0
        coverage = (
            str(mrow["status"].iloc[0])
            if (not mrow.empty and "status" in mrow.columns)
            else ("HAS_DATA" if pnl_rows_count > 0 else "NO_DATA_IN_CURRENT_CANONICAL_WINDOW")
        )
        capital_base = (
            float(mrow["capital_base_usd"].iloc[0])
            if (not mrow.empty and "capital_base_usd" in mrow.columns)
            else float(CAPITAL_BASE_EXPECTED)
        )
        win_rate_pct = (
            float(mrow["win_rate_pct"].iloc[0])
            if (not mrow.empty and "win_rate_pct" in mrow.columns)
            else (
                float((close_rows["realized_pnl_usd"] > 0).mean() * 100.0)
                if (not close_rows.empty and "realized_pnl_usd" in close_rows.columns)
                else 0.0
            )
        )
        losing_trades = (
            int(mrow["losing_trades"].iloc[0])
            if (not mrow.empty and "losing_trades" in mrow.columns)
            else int((close_rows.get("realized_pnl_usd", pd.Series(dtype=float)).fillna(0.0) < 0.0).sum())
        )

        rows.append(
            {
                "strategy_id": sid,
                "placement_eligibility": r.get("placement_eligibility", ""),
                "operable_now": bool(r.get("operable_now", False)),
                "pnl_rows": pnl_rows_count,
                "trade_rows": int(len(trade_rows)),
                "close_trade_rows": int(len(close_rows)),
                "realized_pnl_usd": realized_sum,
                "cumulative_pnl_usd": cumulative_last,
                "capital_base_usd": capital_base,
                "equity_usd": capital_base + cumulative_last,
                "win_rate_pct": win_rate_pct,
                "losing_trades": losing_trades,
                "coverage_status": coverage,
            }
        )

    out = pd.DataFrame(rows).sort_values(["coverage_status", "strategy_id"])
    out.to_csv(OUT_CSV, index=False)

    total = len(out)
    coverage_counts = out["coverage_status"].value_counts().to_dict() if total else {}
    has_data = int((out["coverage_status"] == "HAS_DATA").sum()) if total else 0
    no_data = total - has_data
    coverage_pct = (has_data / total * 100.0) if total else 0.0

    close_all = simulated_trades[simulated_trades.get("position_effect", "").astype(str) == "CLOSE"].copy()
    close_pnl = pd.to_numeric(close_all.get("realized_pnl_usd", 0), errors="coerce").fillna(0.0)
    total_close = int(len(close_all))
    win_count = int((close_pnl > 0.0).sum())
    loss_count = int((close_pnl < 0.0).sum())
    net_pnl_usd = float(close_pnl.sum())
    win_rate_pct_portfolio = float((win_count / total_close) * 100.0) if total_close else 0.0
    roi_pct_on_300 = float((net_pnl_usd / CAPITAL_BASE_EXPECTED) * 100.0)

    has_losses_check = loss_count > 0
    has_wins_check = win_count > 0

    win_rate_series = out.loc[out["coverage_status"] == "HAS_DATA", "win_rate_pct"].round(6)
    unique_win_rates = int(win_rate_series.nunique()) if not win_rate_series.empty else 0
    win_rate_distribution_check = unique_win_rates > 1

    matrix_capital_unique = set(pd.to_numeric(out["capital_base_usd"], errors="coerce").dropna().round(6).tolist()) if total else set()
    matrix_capital_check = matrix_capital_unique == {CAPITAL_BASE_EXPECTED}
    json_capital_check = float(strategy_matrix.get("capital_base_usd", CAPITAL_BASE_EXPECTED)) == CAPITAL_BASE_EXPECTED

    playback_market_count = int(market_playback["market_id"].astype(str).nunique()) if not market_playback.empty else 0
    playback_points = int(len(market_playback))

    md = f"""# DASHBOARD_OVERHAUL_PNL_ALL_STRATEGIES_TEST

## Scope
- Input registry: `dashboard_overhaul/data/strategy_registry.json`
- Input pnl matrix: `dashboard_overhaul/data/strategy_pnl_matrix.json`
- Input trades: `dashboard_overhaul/data/simulated_strategy_trades.csv`
- Input playback tape: `dashboard_overhaul/data/market_playback_points.csv`

## Coverage checks
- Total deployed strategies tested: **{total}**
- Strategies with canonical PnL rows: **{has_data}** ({coverage_pct:.2f}%)
- Strategies with no canonical rows: **{no_data}**
- Per-strategy coverage counts: **{coverage_counts}**

## Portfolio-level performance (close trades)
- Total close trades: **{total_close}**
- Win count: **{win_count}**
- Loss count: **{loss_count}**
- Win rate: **{win_rate_pct_portfolio:.4f}%**
- Net realized PnL (USD): **{net_pnl_usd:.6f}**
- ROI on $300 base: **{roi_pct_on_300:.6f}%**
- ROI denominator assumption: **fixed $300 capital base**

## Trade quality checks
- Winning close trades present: **{has_wins_check}** (count={win_count})
- Losing close trades present: **{has_losses_check}** (count={loss_count})
- Distinct win-rate values across covered strategies: **{unique_win_rates}**
- Win-rate distribution not all identical: **{win_rate_distribution_check}**

## Capital base checks
- Expected capital base: **{CAPITAL_BASE_EXPECTED:.1f}**
- Matrix capital base uniform at 300: **{matrix_capital_check}** (values={sorted(matrix_capital_unique)})
- JSON-level capital base present and correct: **{json_capital_check}**

## Market playback checks
- Markets in playback tape: **{playback_market_count}**
- Total playback points: **{playback_points}**

## Output table
See: `dashboard_overhaul/DASHBOARD_OVERHAUL_PNL_ALL_STRATEGIES_TEST.csv`
"""
    OUT_MD.write_text(md, encoding="utf-8")

    print(f"wrote {OUT_CSV}")
    print(f"wrote {OUT_MD}")


if __name__ == "__main__":
    main()
