from __future__ import annotations

import csv
import json
from pathlib import Path


def main() -> None:
    repo_root = Path(__file__).resolve().parents[2]
    portfolio_csv = repo_root / "runs/STAGE3C_20260306T054554Z/stage10_paper_desk/portfolio_state_log.csv"
    pnl_json = repo_root / "runs/STAGE3C_20260306T054554Z/stage10_paper_desk/pnl_attribution_report.json"

    with portfolio_csv.open("r", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    cash = [float(r["cash"]) for r in rows]
    peak = cash[0] if cash else 0.0
    max_dd_abs = 0.0
    for c in cash:
        if c > peak:
            peak = c
        dd = peak - c
        if dd > max_dd_abs:
            max_dd_abs = dd

    max_dd_pct = (max_dd_abs / peak) if peak > 0 else 0.0
    pnl = json.loads(pnl_json.read_text(encoding="utf-8"))

    out = {
        "source_run_id": "STAGE3C_20260306T054554Z",
        "sample_points": len(rows),
        "starting_capital_usd": pnl.get("starting_capital"),
        "ending_cash_usd": pnl.get("ending_cash"),
        "realized_pnl_total_usd": pnl.get("realized_pnl_total"),
        "executed_trade_count": pnl.get("executed_trade_count"),
        "max_drawdown_abs_usd": round(max_dd_abs, 6),
        "max_drawdown_pct_of_peak": round(max_dd_pct, 6),
        "provisional": True,
        "note": "Derived from short stage10 sample; not long-horizon evidence.",
    }

    out_path = repo_root / "runs/phase22_pnl_drawdown_snapshot.json"
    out_path.write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(out_path)


if __name__ == "__main__":
    main()
