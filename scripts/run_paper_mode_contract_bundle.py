#!/usr/bin/env python3
"""Run B8's credential-free, non-executing paper-mode contract bundle."""

from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.prism_director.trading.paper_mode_contract_bundle import (  # noqa: E402
    run_paper_mode_contract_bundle,
)


def _write_json_atomically(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        "w", encoding="utf-8", dir=path.parent, delete=False
    ) as temporary:
        json.dump(payload, temporary, indent=2, sort_keys=True)
        temporary.write("\n")
        temporary_path = Path(temporary.name)
    temporary_path.replace(path)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path, help="JSON result artifact path")
    parser.add_argument(
        "--now-epoch-s",
        type=float,
        default=1_800_000_000.0,
        help="fixture evaluation time (default: deterministic paper fixture time)",
    )
    args = parser.parse_args()

    result = run_paper_mode_contract_bundle(now_epoch_s=args.now_epoch_s, environ=os.environ)
    _write_json_atomically(args.out, result)
    print(json.dumps({"status": result["status"], "out": str(args.out)}, sort_keys=True))
    return 0 if result["bundle_passed"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
