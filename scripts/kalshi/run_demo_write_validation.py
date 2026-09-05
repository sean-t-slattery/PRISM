#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

REPO_ROOT = Path(__file__).resolve().parents[2]
PRISM_RUNNER = REPO_ROOT / "scripts" / "run_prism_driven_demo_validation.py"
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))


def now_id() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def bounded_notional_cents(args: argparse.Namespace) -> int:
    px = args.no_price if args.no_price is not None else args.yes_price
    if px is None:
        px = 1
    return max(1, min(500, int(args.count) * int(px)))


def build_delegate_command(args: argparse.Namespace) -> List[str]:
    cmd = [
        sys.executable,
        str(PRISM_RUNNER),
        "--run-id",
        args.run_id,
        "--out-root",
        args.out_root,
        "--max-markets",
        "1",
        "--max-trades",
        "1",
        "--max-notional-cents",
        str(bounded_notional_cents(args)),
        "--observe-seconds",
        "8",
        "--allowlist",
        args.ticker,
    ]
    if args.execute:
        cmd.extend(["--execute", "--approval-token", args.approval_token])
    return cmd


def main() -> None:
    from src.prism_director.alpha_rebuild.write_boundary import assert_legacy_write_entrypoint_retired

    assert_legacy_write_entrypoint_retired("scripts/kalshi/run_demo_write_validation.py")
    p = argparse.ArgumentParser(
        description=(
            "Compatibility wrapper for legacy demo-write validation. "
            "All live demo writes must route through the sanctioned PRISM-driven runner."
        )
    )
    p.add_argument("--run-id", default=f"kalshi-demo-write-validate-{now_id()}")
    p.add_argument("--out-root", default="runs")
    p.add_argument("--ticker", required=True)
    p.add_argument("--side", default="no", choices=["yes", "no"])
    p.add_argument("--action", default="buy", choices=["buy", "sell"])
    p.add_argument("--order-type", default="limit", choices=["limit", "market"])
    p.add_argument("--count", type=int, default=1)
    p.add_argument("--yes-price", type=int, default=None)
    p.add_argument("--no-price", type=int, default=1)
    p.add_argument("--execute", action="store_true")
    p.add_argument("--approval-token", default="")
    p.add_argument("--attempt-cancel", action="store_true")
    args = p.parse_args()

    run_dir = Path(args.out_root) / args.run_id / "kalshi_demo_write_validation"
    run_dir.mkdir(parents=True, exist_ok=True)

    delegate_cmd = build_delegate_command(args)
    delegated_summary_path = Path(args.out_root) / args.run_id / "prism_driven_demo_validation" / "summary.json"

    unsupported_legacy_inputs: List[str] = []
    if args.side != "no":
        unsupported_legacy_inputs.append("side")
    if args.action != "buy":
        unsupported_legacy_inputs.append("action")
    if args.order_type != "limit":
        unsupported_legacy_inputs.append("order_type")
    if args.count != 1:
        unsupported_legacy_inputs.append("count")
    if args.yes_price is not None:
        unsupported_legacy_inputs.append("yes_price")
    if args.no_price != 1:
        unsupported_legacy_inputs.append("no_price")
    if args.attempt_cancel:
        unsupported_legacy_inputs.append("attempt_cancel")

    out: Dict[str, Any] = {
        "run_id": args.run_id,
        "legacy_script": "scripts/kalshi/run_demo_write_validation.py",
        "disposition": "ROUTE_TO_PRISM_RUNNER",
        "execute": bool(args.execute),
        "requested_ticker": args.ticker,
        "delegate_script": str(PRISM_RUNNER.relative_to(REPO_ROOT)),
        "delegate_command": delegate_cmd,
        "delegated_summary_path": str(delegated_summary_path),
        "bounded_notional_cents": bounded_notional_cents(args),
        "legacy_args": {
            "side": args.side,
            "action": args.action,
            "order_type": args.order_type,
            "count": args.count,
            "yes_price": args.yes_price,
            "no_price": args.no_price,
            "attempt_cancel": args.attempt_cancel,
        },
        "unsupported_legacy_inputs": unsupported_legacy_inputs,
        "note": (
            "This wrapper no longer provides an independent demo write surface. "
            "Actual execution authority is delegated to scripts/run_prism_driven_demo_validation.py, "
            "which keeps the PRISM decision artifact as the gating surface."
        ),
    }

    if not args.execute:
        out["executed"] = False
        out["status"] = "preview_only"
        (run_dir / "write_validation.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(json.dumps(out, indent=2, sort_keys=True))
        return

    proc = subprocess.run(delegate_cmd, cwd=str(REPO_ROOT), capture_output=True, text=True)
    out["executed"] = proc.returncode == 0
    out["delegate_returncode"] = proc.returncode
    out["delegate_stdout"] = proc.stdout
    out["delegate_stderr"] = proc.stderr

    if delegated_summary_path.exists():
        try:
            out["delegated_summary"] = json.loads(delegated_summary_path.read_text(encoding="utf-8"))
        except Exception as exc:
            out["delegated_summary_read_error"] = str(exc)

    out["status"] = "delegated_success" if proc.returncode == 0 else "delegated_failure"
    (run_dir / "write_validation.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2, sort_keys=True))

    if proc.returncode != 0:
        raise SystemExit(proc.returncode)


if __name__ == "__main__":
    main()
