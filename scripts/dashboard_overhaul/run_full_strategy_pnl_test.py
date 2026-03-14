#!/usr/bin/env python3
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "dashboard_overhaul" / "data"
OUT_CSV = ROOT / "dashboard_overhaul" / "DASHBOARD_OVERHAUL_PNL_ALL_STRATEGIES_TEST.csv"
OUT_MD = ROOT / "dashboard_overhaul" / "DASHBOARD_OVERHAUL_PNL_ALL_STRATEGIES_TEST.md"


def main() -> None:
    strategy_registry = json.loads((DATA_DIR / "strategy_registry.json").read_text(encoding="utf-8"))
    strategy_matrix = json.loads((DATA_DIR / "strategy_pnl_matrix.json").read_text(encoding="utf-8"))
    simulated_trades = pd.read_csv(DATA_DIR / "simulated_strategy_trades.csv")

    matrix_items = strategy_matrix.get("items", []) if isinstance(strategy_matrix, dict) else strategy_matrix
    matrix_df = pd.DataFrame(matrix_items)
    if matrix_df.empty:
        matrix_df = pd.DataFrame(columns=["strategy_id", "count", "status", "last_cumulative_pnl", "realized_pnl_sum"])

    reg_df = pd.DataFrame(strategy_registry)
    reg_df["strategy_id"] = reg_df.get("strategy_spec_id", reg_df.get("strategy_id", "")).astype(str)

    rows = []
    for _, r in reg_df.iterrows():
        sid = str(r["strategy_id"])
        mrow = matrix_df[matrix_df.get("strategy_id", "").astype(str) == sid]
        trade_rows = simulated_trades[simulated_trades.get("strategy_id", "").astype(str) == sid]

        realized_sum = (
            float(mrow["realized_pnl_sum"].iloc[0])
            if (not mrow.empty and "realized_pnl_sum" in mrow.columns)
            else (float(trade_rows.get("realized_pnl", pd.Series(dtype=float)).fillna(0.0).sum()) if not trade_rows.empty else 0.0)
        )
        cumulative_last = (
            float(mrow["last_cumulative_pnl"].iloc[0])
            if (not mrow.empty and "last_cumulative_pnl" in mrow.columns)
            else realized_sum
        )
        pnl_rows_count = int(mrow["count"].iloc[0]) if (not mrow.empty and "count" in mrow.columns) else 0
        coverage = (
            str(mrow["status"].iloc[0])
            if (not mrow.empty and "status" in mrow.columns)
            else ("HAS_DATA" if pnl_rows_count > 0 else "NO_DATA_IN_CURRENT_CANONICAL_WINDOW")
        )

        rows.append(
            {
                "strategy_id": sid,
                "placement_eligibility": r.get("placement_eligibility", ""),
                "operable_now": bool(r.get("operable_now", False)),
                "pnl_rows": pnl_rows_count,
                "trade_rows": int(len(trade_rows)),
                "realized_pnl_sum": realized_sum,
                "last_cumulative_pnl": cumulative_last,
                "coverage_status": coverage,
            }
        )

    out = pd.DataFrame(rows).sort_values(["coverage_status", "strategy_id"])
    out.to_csv(OUT_CSV, index=False)

    total = len(out)
    has_data = int((out["coverage_status"] == "HAS_DATA").sum())
    no_data = total - has_data
    pct = (has_data / total * 100.0) if total else 0.0

    md = f"""# DASHBOARD_OVERHAUL_PNL_ALL_STRATEGIES_TEST

## Scope
- Input registry: `dashboard_overhaul/data/strategy_registry.json`
- Input pnl: `dashboard_overhaul/data/pnl_cumulative.json`
- Input trades: `dashboard_overhaul/data/simulated_strategy_trades.csv`

## Results
- Total deployed strategies tested: **{total}**
- Strategies with canonical PnL rows: **{has_data}** ({pct:.2f}%)
- Strategies with no canonical rows: **{no_data}**

## Why some strategies show no data
Current canonical execution logs for this dashboard window attribute trades to a subset of strategies only. Strategies without canonical trade rows are now explicitly classified as `NO_DATA_IN_CURRENT_CANONICAL_WINDOW`.

## Output table
See: `dashboard_overhaul/DASHBOARD_OVERHAUL_PNL_ALL_STRATEGIES_TEST.csv`
"""
    OUT_MD.write_text(md, encoding="utf-8")

    print(f"wrote {OUT_CSV}")
    print(f"wrote {OUT_MD}")


if __name__ == "__main__":
    main()
