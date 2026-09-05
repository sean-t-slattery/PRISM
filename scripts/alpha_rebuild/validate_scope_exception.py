#!/usr/bin/env python3
"""Validate the A0 credential-scope exception without contacting Kalshi."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.prism_director.alpha_rebuild.scope_exception import (
    load_scope_exception,
    sha256_file,
    validate_scope_exception,
)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--exception",
        type=Path,
        default=Path("docs/project-plan/alpha-rebuild/A0_CREDENTIAL_SCOPE_EXCEPTION.json"),
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=Path("docs/project-plan/alpha-rebuild/A0_CREDENTIAL_SCOPE_EXCEPTION_VALIDATION.json"),
    )
    args = parser.parse_args()
    exception_path = args.exception if args.exception.is_absolute() else REPO_ROOT / args.exception
    output_path = args.out if args.out.is_absolute() else REPO_ROOT / args.out
    payload = load_scope_exception(exception_path)
    errors = validate_scope_exception(payload)
    report = {
        "artifact_type": "A0_CREDENTIAL_SCOPE_EXCEPTION_VALIDATION",
        "generated_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "exception_path": exception_path.relative_to(REPO_ROOT).as_posix(),
        "exception_sha256": sha256_file(exception_path),
        "status": "PASS" if not errors else "FAIL",
        "errors": errors,
        "assertion": "The venue least-privilege test remains waived, not passed.",
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, sort_keys=True))
    if errors:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
