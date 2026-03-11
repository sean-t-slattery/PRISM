from __future__ import annotations

from pathlib import Path
import sys

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.prism_director.stage7.block_c_signal_research import BlockCConfig, run_block_c_signal_research


if __name__ == "__main__":
    repo_root = Path(__file__).resolve().parents[1]
    outputs = run_block_c_signal_research(BlockCConfig(repo_root=repo_root, budget_usd=300.0, fee_per_contract=0.01))
    for k, v in outputs.items():
        print(f"{k}: {v}")
