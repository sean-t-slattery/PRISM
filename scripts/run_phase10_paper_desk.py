from __future__ import annotations

import argparse
import os
import sys

sys.path.insert(0, os.getcwd())

from src.prism_director.stage10.paper_desk import Phase10PaperDeskConfig, run_phase10_paper_desk


def _latest_run_with_stage7(runs_root: str) -> str:
    candidates = []
    if not os.path.isdir(runs_root):
        raise RuntimeError(f"runs_root not found: {runs_root}")
    for run_id in os.listdir(runs_root):
        root = os.path.join(runs_root, run_id)
        if not os.path.isdir(root):
            continue
        p1 = os.path.join(root, "stage7", "BACKTEST_RESULTS.csv")
        p2 = os.path.join(root, "stage7_research", "BACKTEST_RESULTS.csv")
        if os.path.exists(p1) or os.path.exists(p2):
            candidates.append(run_id)
    if not candidates:
        raise RuntimeError("No run with stage7 backtest artifact found")
    return sorted(candidates)[-1]


def main() -> None:
    ap = argparse.ArgumentParser(description="Run Phase10 paper desk replay + forward simulation")
    ap.add_argument("--run-id", default="", help="Stage3 run id. If omitted, auto-select latest with stage7 backtest")
    ap.add_argument("--runs-root", default="runs")
    ap.add_argument("--capital", type=float, default=300.0)
    ap.add_argument("--max-contracts", type=int, default=25)
    ap.add_argument("--replay-fraction", type=float, default=0.7)
    ap.add_argument("--reserve-floor", type=float, default=180.0)
    ap.add_argument("--max-concurrent", type=int, default=4)
    ap.add_argument("--settlement-lag", type=int, default=4)
    args = ap.parse_args()

    run_id = args.run_id or _latest_run_with_stage7(args.runs_root)
    out_dir = run_phase10_paper_desk(
        cfg=Phase10PaperDeskConfig(
            stage3_run_id=run_id,
            runs_root=args.runs_root,
            starting_capital=args.capital,
            max_contracts_per_trade=args.max_contracts,
            replay_fraction=args.replay_fraction,
            reserve_cash_floor_usd=args.reserve_floor,
            max_concurrent_positions=args.max_concurrent,
            settlement_lag_trades=args.settlement_lag,
        )
    )
    print(out_dir)


if __name__ == "__main__":
    main()
