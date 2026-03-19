#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))


def now_id() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def main() -> None:
    p = argparse.ArgumentParser(description="GATED demo write smoke (OFF by default)")
    p.add_argument("--run-id", default=f"kalshi-demo-write-gate-{now_id()}")
    p.add_argument("--out-root", default="runs")
    p.add_argument("--approval-token", default="")
    p.add_argument("--execute", action="store_true")
    args = p.parse_args()

    run_dir = Path(args.out_root) / args.run_id / "kalshi_demo_write_gate"
    run_dir.mkdir(parents=True, exist_ok=True)

    gate_enabled = os.environ.get("KALSHI_DEMO_WRITE_ENABLE", "0") == "1"
    expected_token = os.environ.get("KALSHI_DEMO_WRITE_APPROVAL_TOKEN", "")
    env_demo = os.environ.get("KALSHI_ENV", "").strip().lower() == "demo"

    result = {
        "run_id": args.run_id,
        "env_demo": env_demo,
        "gate_enabled": gate_enabled,
        "execute_flag": bool(args.execute),
        "executed": False,
        "reason": "",
    }

    if not env_demo:
        result["reason"] = "blocked: KALSHI_ENV must be demo"
    elif not gate_enabled:
        result["reason"] = "blocked: KALSHI_DEMO_WRITE_ENABLE != 1"
    elif not args.execute:
        result["reason"] = "prepared_not_executed: --execute not set"
    elif not expected_token or args.approval_token != expected_token:
        result["reason"] = "blocked: approval token mismatch"
    else:
        # Extra fail-safe in this pass: we do not actually submit write requests.
        result["executed"] = False
        result["reason"] = "prepared_not_executed: write path intentionally disabled in integration pass"

    (run_dir / "write_gate_result.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
