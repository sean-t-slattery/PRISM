from __future__ import annotations

import json
import os
import sys
from pathlib import Path

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from src.prism_director.stage15.strict_evaluation import build_reports


if __name__ == "__main__":
    out = build_reports(Path(REPO_ROOT))
    print(json.dumps(out, indent=2))
