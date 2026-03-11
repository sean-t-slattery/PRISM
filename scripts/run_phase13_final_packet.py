from __future__ import annotations

import argparse
import os
import sys

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from src.prism_director.stage13 import Phase13Config, run_phase13_final_packet


def main() -> None:
    p = argparse.ArgumentParser(description="Build PRISM Phase 13 final approval-ready packet")
    p.add_argument("--run-id", required=True, help="Run id under runs/")
    p.add_argument("--runs-root", default="runs")
    p.add_argument("--packet-root", default="Phase 13")
    args = p.parse_args()

    out_dir = run_phase13_final_packet(
        Phase13Config(
            stage3_run_id=str(args.run_id),
            runs_root=str(args.runs_root),
            packet_root=str(args.packet_root),
        )
    )
    print(f"OK: phase13 final packet written to {out_dir}")


if __name__ == "__main__":
    main()
