#!/usr/bin/env python3
"""Offline verification for one immutable A1 point-in-time partition."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.prism_director.alpha_rebuild.a1_capture import validate_partition_manifest


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    manifest = args.manifest if args.manifest.is_absolute() else REPO_ROOT / args.manifest
    report = {
        "artifact_type": "A1_SEED_PARTITION_VALIDATION",
        "generated_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        **validate_partition_manifest(manifest, repo_root=REPO_ROOT),
    }
    if args.out:
        output = args.out if args.out.is_absolute() else REPO_ROOT / args.out
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, sort_keys=True))
    if report["status"] != "PASS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
