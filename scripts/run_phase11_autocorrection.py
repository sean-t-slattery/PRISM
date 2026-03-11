from __future__ import annotations

import argparse
import os
import sys

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from src.prism_director.stage11.workflow import Phase11Config, run_phase11_autonomous_correction


def main() -> None:
    p = argparse.ArgumentParser(description="Run PRISM Phase 11 autonomous correction loop")
    p.add_argument("--run-id", required=True, help="Stage 3/7 run id under runs/")
    p.add_argument("--runs-root", default="runs")
    p.add_argument("--source-csv", default=None, help="Optional explicit source strategy CSV path")
    p.add_argument("--min-trades-support", type=int, default=5)
    p.add_argument("--min-hit-rate", type=float, default=0.50)
    p.add_argument("--severe-hit-rate", type=float, default=0.40)
    p.add_argument("--min-pnl-mean", type=float, default=0.0)
    p.add_argument("--severe-pnl-sum", type=float, default=-0.10)
    p.add_argument("--min-health-score", type=float, default=0.0)
    args = p.parse_args()

    cfg = Phase11Config(
        stage3_run_id=str(args.run_id),
        runs_root=str(args.runs_root),
        source_csv=str(args.source_csv) if args.source_csv else None,
        min_trades_support=int(args.min_trades_support),
        min_hit_rate=float(args.min_hit_rate),
        severe_hit_rate=float(args.severe_hit_rate),
        min_pnl_mean=float(args.min_pnl_mean),
        severe_pnl_sum=float(args.severe_pnl_sum),
        min_health_score=float(args.min_health_score),
    )

    out_dir = run_phase11_autonomous_correction(cfg)
    print(f"OK: phase11 autonomous correction artifacts written to {out_dir}")


if __name__ == "__main__":
    main()
