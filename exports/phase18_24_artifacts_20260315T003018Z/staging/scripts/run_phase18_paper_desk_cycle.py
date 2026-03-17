from __future__ import annotations

import runpy
from pathlib import Path


def main() -> None:
    target = Path(__file__).resolve().parent / "phase18" / "run_paper_desk_cycle.py"
    runpy.run_path(str(target), run_name="__main__")


if __name__ == "__main__":
    main()
