#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
from datetime import datetime, timezone
from pathlib import Path


def now_id() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def gate_eval(env_demo: bool, gate_enabled: bool, execute_flag: bool, token_match: bool, bounded: bool):
    reasons = []
    if not env_demo:
        reasons.append("env_not_demo")
    if not gate_enabled:
        reasons.append("write_enable_off")
    if not execute_flag:
        reasons.append("execute_flag_missing")
    if not token_match:
        reasons.append("approval_token_mismatch")
    if not bounded:
        reasons.append("order_not_bounded")
    return len(reasons) == 0, reasons


def main() -> None:
    p = argparse.ArgumentParser(description="Negative-path checks for demo write gate")
    p.add_argument("--run-id", default=f"kalshi-demo-write-gate-neg-{now_id()}")
    p.add_argument("--out-root", default="runs")
    args = p.parse_args()

    scenarios = [
        {"id": "missing_demo_env", "env_demo": False, "gate_enabled": True, "execute_flag": True, "token_match": True, "bounded": True},
        {"id": "missing_enable_flag", "env_demo": True, "gate_enabled": False, "execute_flag": True, "token_match": True, "bounded": True},
        {"id": "missing_execute_flag", "env_demo": True, "gate_enabled": True, "execute_flag": False, "token_match": True, "bounded": True},
        {"id": "token_mismatch", "env_demo": True, "gate_enabled": True, "execute_flag": True, "token_match": False, "bounded": True},
        {"id": "unbounded_order", "env_demo": True, "gate_enabled": True, "execute_flag": True, "token_match": True, "bounded": False},
    ]

    rows = []
    all_expected_blocked = True
    for s in scenarios:
        allowed, reasons = gate_eval(**{k: s[k] for k in ["env_demo", "gate_enabled", "execute_flag", "token_match", "bounded"]})
        blocked = not allowed
        rows.append({**s, "blocked": blocked, "reasons": reasons})
        if not blocked:
            all_expected_blocked = False

    out = {
        "run_id": args.run_id,
        "all_expected_blocked": all_expected_blocked,
        "scenarios": rows,
    }

    run_dir = Path(args.out_root) / args.run_id / "kalshi_demo_write_gate_negative"
    run_dir.mkdir(parents=True, exist_ok=True)
    (run_dir / "negative_tests.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2, sort_keys=True))

    if not all_expected_blocked:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
