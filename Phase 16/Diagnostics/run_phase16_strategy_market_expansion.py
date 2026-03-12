from __future__ import annotations

from pathlib import Path
import sys

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.prism_director.phase16 import Phase16Config, run_phase16


if __name__ == "__main__":
    outputs = run_phase16(Phase16Config(repo_root=REPO_ROOT, budget_usd=300.0, fee_per_contract=0.01))
    for k, v in outputs.items():
        print(f"{k}: {v}")
