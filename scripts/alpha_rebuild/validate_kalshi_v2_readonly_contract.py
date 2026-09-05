#!/usr/bin/env python3
"""Validate PRISM's offline Kalshi V2 read-only fixture corpus.

This command is intentionally offline.  It cannot authenticate, open a socket,
or issue a REST request, and it does not change a venue or a research cohort.
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.prism_kalshi_live.connectors.kalshi_v2_readonly import audit_fixture_corpus


def main() -> None:
    parser = argparse.ArgumentParser(description="Audit documented Kalshi V2 read-only fixtures without network access.")
    parser.add_argument(
        "--fixtures",
        type=Path,
        default=Path("src/prism_kalshi_live/fixtures/kalshi_v2_readonly"),
        help="Fixture corpus directory, relative to the repository unless absolute.",
    )
    parser.add_argument("--out", type=Path, help="Optional path for the machine-readable audit report.")
    parser.add_argument("--check", action="store_true", help="Exit non-zero unless the fixture corpus passes.")
    args = parser.parse_args()

    fixtures = args.fixtures if args.fixtures.is_absolute() else REPO_ROOT / args.fixtures
    report = audit_fixture_corpus(fixtures)
    report["fixture_directory"] = args.fixtures.as_posix()
    report["generated_at"] = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    encoded = json.dumps(report, indent=2, sort_keys=True) + "\n"
    if args.out:
        output = args.out if args.out.is_absolute() else REPO_ROOT / args.out
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(encoded, encoding="utf-8")
    print(encoded, end="")
    if args.check and report["summary"]["status"] != "PASS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
