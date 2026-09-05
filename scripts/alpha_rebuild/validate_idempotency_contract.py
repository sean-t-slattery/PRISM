#!/usr/bin/env python3
"""Validate the fail-closed A0 idempotency/retry contract offline."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.prism_director.alpha_rebuild.idempotency import validate_idempotency_contract


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate A0 fail-closed retry/idempotency rules without network access.")
    parser.add_argument(
        "--contract",
        type=Path,
        default=Path("docs/project-plan/alpha-rebuild/A0_IDEMPOTENCY_AND_RETRY_CONTRACT.json"),
    )
    parser.add_argument("--out", type=Path, help="Optional machine-readable validation output path.")
    args = parser.parse_args()
    path = args.contract if args.contract.is_absolute() else REPO_ROOT / args.contract
    contract_bytes = path.read_bytes()
    contract = json.loads(contract_bytes)
    errors = validate_idempotency_contract(contract)
    report = {
        "artifact_type": "A0_IDEMPOTENCY_AND_RETRY_CONTRACT_VALIDATION",
        "generated_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "contract": args.contract.as_posix(),
        "contract_sha256": hashlib.sha256(contract_bytes).hexdigest(),
        "scenario_count": len(contract.get("scenarios", [])),
        "status": "PASS" if not errors else "FAIL",
        "errors": errors,
        "live_mutation_validation": contract.get("live_mutation_validation"),
        "promotion_effect": "NONE",
    }
    encoded = json.dumps(report, indent=2, sort_keys=True) + "\n"
    if args.out:
        output = args.out if args.out.is_absolute() else REPO_ROOT / args.out
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(encoded, encoding="utf-8")
    print(encoded, end="")
    if errors:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
