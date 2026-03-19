#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.prism_kalshi_live.connectors.kalshi_rest import KalshiRestClient


def now_id() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def _gate_check(args, expected_token: str) -> Dict[str, Any]:
    checks = {
        "env_demo": os.environ.get("KALSHI_ENV", "").strip().lower() == "demo",
        "write_enable": os.environ.get("KALSHI_DEMO_WRITE_ENABLE", "0") == "1",
        "execute_flag": bool(args.execute),
        "approval_token_match": bool(expected_token) and args.approval_token == expected_token,
        "bounded_count": args.count == 1,
        "bounded_price": 1 <= args.no_price <= 99,
        "bounded_type": args.order_type == "limit",
        "bounded_action": args.action == "buy",
        "bounded_side": args.side in {"no", "yes"},
    }
    allowed = all(checks.values())
    return {"allowed": allowed, "checks": checks}


def _pick_order_id(resp: Dict[str, Any]) -> str | None:
    for k in ("order_id", "id"):
        if k in resp and resp[k]:
            return str(resp[k])
    order = resp.get("order") if isinstance(resp, dict) else None
    if isinstance(order, dict):
        for k in ("order_id", "id"):
            if k in order and order[k]:
                return str(order[k])
    return None


def main() -> None:
    p = argparse.ArgumentParser(description="Bounded gated demo write validation")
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

    expected_token = os.environ.get("KALSHI_DEMO_WRITE_APPROVAL_TOKEN", "")
    gate = _gate_check(args, expected_token)

    out: Dict[str, Any] = {
        "run_id": args.run_id,
        "env": os.environ.get("KALSHI_ENV", ""),
        "base_url": os.environ.get("KALSHI_DEMO_API_ROOT", ""),
        "gate": gate,
        "executed": False,
        "pre_user_data_timestamp": None,
        "post_user_data_timestamp": None,
        "submission": None,
        "order_lookup": None,
        "orders_snapshot": None,
        "historical_orders_snapshot": None,
        "fills_snapshot": None,
        "cancel": None,
        "decrease": None,
    }

    order_payload = {
        "ticker": args.ticker,
        "client_order_id": str(uuid.uuid4()),
        "type": args.order_type,
        "action": args.action,
        "side": args.side,
        "count": args.count,
        "yes_price": args.yes_price,
        "no_price": args.no_price,
        "expiration_ts": None,
        "sell_position_floor": None,
        "buy_max_cost": None,
    }
    out["order_payload_sanitized"] = {
        "ticker": args.ticker,
        "type": args.order_type,
        "action": args.action,
        "side": args.side,
        "count": args.count,
        "yes_price": args.yes_price,
        "no_price": args.no_price,
    }

    if not gate["allowed"]:
        out["reason"] = "blocked_by_gate"
        (run_dir / "write_validation.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(json.dumps(out, indent=2, sort_keys=True))
        raise SystemExit(2)

    client = KalshiRestClient(require_auth=True)

    try:
        out["pre_user_data_timestamp"] = client._request_json("/exchange/user_data_timestamp", method="GET")
    except Exception as exc:
        out["pre_user_data_timestamp"] = {"error": str(exc)}

    # Submission
    try:
        submission = client.create_order(order_payload)
        out["executed"] = True
        out["submission"] = submission

        oid = _pick_order_id(submission)
        out["order_id_present"] = bool(oid)

        if oid:
            try:
                out["order_lookup"] = client.get_order(oid)
            except Exception as exc:
                out["order_lookup"] = {"error": str(exc)}

            try:
                out["orders_snapshot"] = client.get_orders({"ticker": args.ticker, "limit": 20})
            except Exception as exc:
                out["orders_snapshot"] = {"error": str(exc)}

            try:
                out["historical_orders_snapshot"] = client.get_historical_orders({"ticker": args.ticker, "limit": 20})
            except Exception as exc:
                out["historical_orders_snapshot"] = {"error": str(exc)}

            try:
                out["fills_snapshot"] = client.get_fills({"order_id": oid, "limit": 20})
            except Exception as exc:
                out["fills_snapshot"] = {"error": str(exc)}

            if args.attempt_cancel:
                try:
                    out["cancel"] = client.cancel_order(oid)
                except Exception as exc:
                    out["cancel"] = {"error": str(exc)}
    except Exception as exc:
        out["executed"] = False
        out["submission_error"] = str(exc)

    try:
        out["post_user_data_timestamp"] = client._request_json("/exchange/user_data_timestamp", method="GET")
    except Exception as exc:
        out["post_user_data_timestamp"] = {"error": str(exc)}

    (run_dir / "write_validation.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2, sort_keys=True))

    if not out.get("executed"):
        raise SystemExit(2)


if __name__ == "__main__":
    main()
