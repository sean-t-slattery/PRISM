#!/usr/bin/env python3
"""Validate A2.0 semantic artifacts without running a model or touching data."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.prism_director.alpha_rebuild.semantics import semantic_gate


def _load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate PRISM A2.0 semantic/rejection artifacts.")
    base = REPO_ROOT / "docs/project-plan/alpha-rebuild"
    parser.add_argument("--spec", type=Path, default=base / "A2_MODEL_SEMANTICS_SPEC.json")
    parser.add_argument("--ledger", type=Path, default=base / "A2_ASSUMPTION_AND_REJECTION_LEDGER.json")
    parser.add_argument("--review", type=Path, default=base / "A2_SEMANTIC_REVIEW.json")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--require-pass", action="store_true")
    args = parser.parse_args()

    result = semantic_gate(_load(args.spec), _load(args.ledger), _load(args.review))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, sort_keys=True))
    if args.require_pass and result["state"] != "PASS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
