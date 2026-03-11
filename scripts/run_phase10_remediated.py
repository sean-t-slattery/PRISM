from __future__ import annotations

import json
import os
import sys
from pathlib import Path

sys.path.insert(0, os.getcwd())

from src.prism_director.stage10.remediated_paper_desk import run_phase10_remediated


if __name__ == "__main__":
    result = run_phase10_remediated(Path(os.getcwd()))
    print(json.dumps(result, indent=2))
