from __future__ import annotations

import os
import sys
from pathlib import Path

REPO_ROOT = Path(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.prism_director.stage12 import run_phase12_system_fault_remediated


if __name__ == "__main__":
    dashboard = run_phase12_system_fault_remediated(REPO_ROOT)
    print(f"OK: strict_system_fault_pass={dashboard['summary']['strict_system_fault_pass']}")
