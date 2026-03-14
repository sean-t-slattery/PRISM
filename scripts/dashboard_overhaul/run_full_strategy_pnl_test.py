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
    pnl_cumulative = json.loads((DATA_DIR / "pnl_cumulative.json").read_text(encoding="utf-8"))
    simulated_trades = pd.read_csv(DATA_DIR / "simulated_strategy_trades.csv")

    pnl_items = pnl_cumulative.get("items", []) if isinstance(pnl_cumulative, dict) else pnl_cumulative
    pnl_df = pd.DataFrame(pnl_items)
    if pnl_df.empty:
        pnl_df = pd.DataFrame(columns=["strategy_id", "realized_pnl", "cumulative_pnl", "market_id", "timestamp"])

    reg_df = pd.DataFrame(strategy_registry)
    reg_df["strategy_id"] = reg_df.get("strategy_spec_id", reg_df.get("strategy_id", "")).astype(str)

    rows = []
    for _, r in reg_df.iterrows():
        sid = str(r["strategy_id"])
        pnl_rows = pnl_df[pnl_df.get("strategy_id", "").astype(str) == sid]
        trade_rows = simulated_trades[simulated_trades.get("strategy_id", "").astype(str) == sid]

        realized_sum = float(trade_rows.get("realized_pnl", pd.Series(dtype=float)).fillna(0.0).sum()) if not trade_rows.empty else 0.0
        cumulative_last = float(pnl_rows["cumulative_pnl"].iloc[-1]) if (not pnl_rows.empty and "cumulative_pnl" in pnl_rows.columns) else 0.0
        coverage = "HAS_DATA" if len(pnl_rows) > 0 else "NO_DATA_IN_CURRENT_CANONICAL_WINDOW"

        rows.append(
            {
                "strategy_id": sid,
                "placement_eligibility": r.get("placement_eligibility", ""),
                "operable_now": bool(r.get("operable_now", False)),
                "pnl_rows": int(len(pnl_rows)),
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
