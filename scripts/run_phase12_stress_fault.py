from __future__ import annotations

import argparse
import os
import sys

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from src.prism_director.stage12 import Phase12Config, run_phase12_stress_fault


def main() -> None:
    p = argparse.ArgumentParser(description="Run PRISM Phase 12 stress/fault harness")
    p.add_argument("--run-id", required=True, help="Run id under runs/")
    p.add_argument("--runs-root", default="runs")
    args = p.parse_args()

    out_dir = run_phase12_stress_fault(
        Phase12Config(stage3_run_id=str(args.run_id), runs_root=str(args.runs_root))
    )
    print(f"OK: phase12 stress/fault artifacts written to {out_dir}")


if __name__ == "__main__":
    main()
