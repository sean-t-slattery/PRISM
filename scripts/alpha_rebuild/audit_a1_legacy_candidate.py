#!/usr/bin/env python3
"""Emit an A1 quality audit for a legacy CSV without modifying the data."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.prism_director.alpha_rebuild.point_in_time import legacy_candidate_report


def main() -> None:
    parser = argparse.ArgumentParser(description="Audit a legacy CSV against PRISM's A1 point-in-time contract.")
    parser.add_argument(
        "--candidate",
        type=Path,
        default=Path("data/remediation/block_b/remediated_resolved_dataset.csv"),
    )
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--check-eligible", action="store_true", help="Exit non-zero unless the candidate is eligible.")
    args = parser.parse_args()

    candidate = args.candidate if args.candidate.is_absolute() else REPO_ROOT / args.candidate
    report = legacy_candidate_report(candidate)
    report["candidate"]["path"] = args.candidate.as_posix()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, sort_keys=True))
    if args.check_eligible and report["eligibility"] != "ELIGIBLE":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
