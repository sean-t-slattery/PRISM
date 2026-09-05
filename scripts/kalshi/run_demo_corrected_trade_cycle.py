#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import sys
import time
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


def _fp_to_int(x: Any) -> int:
    try:
        return int(round(float(str(x))))
    except Exception:
        return 0


def _gate(args) -> Dict[str, Any]:
    checks = {
        "env_demo": os.environ.get("KALSHI_ENV", "").strip().lower() == "demo",
        "write_enable": os.environ.get("KALSHI_DEMO_WRITE_ENABLE", "0") == "1",
        "execute_flag": bool(args.execute),
        "approval_token_match": bool(os.environ.get("KALSHI_DEMO_WRITE_APPROVAL_TOKEN", "")) and args.approval_token == os.environ.get("KALSHI_DEMO_WRITE_APPROVAL_TOKEN", ""),
        "single_market": bool(args.ticker),
        "single_cycle": True,
        "bounded_buy_notional_cents": (args.buy_count * args.buy_price) <= 1000,
        "bounded_buy_notional_target_approx_10": abs((args.buy_count * args.buy_price) - 1000) <= 100,
        "bounded_buy_price": 1 <= args.buy_price <= 99,
        "bounded_sell_price": 1 <= args.sell_price <= 99,
        "bounded_count": args.buy_count >= 1,
    }
    return {"allowed": all(checks.values()), "checks": checks}


def _safe_call(fn, *a, **kw):
    try:
        return {"ok": True, "data": fn(*a, **kw)}
    except Exception as exc:
        return {"ok": False, "error": str(exc)}


def main() -> None:
    from src.prism_director.alpha_rebuild.write_boundary import assert_legacy_write_entrypoint_retired

    assert_legacy_write_entrypoint_retired("scripts/kalshi/run_demo_corrected_trade_cycle.py")
    p = argparse.ArgumentParser(description="One bounded corrected demo trade cycle: buy then immediate sell-to-flatten")
    p.add_argument("--run-id", default=f"kalshi-demo-corrected-rerun-{now_id()}")
    p.add_argument("--out-root", default="runs")
    p.add_argument("--ticker", required=True)
    p.add_argument("--side", default="no", choices=["yes", "no"])
    p.add_argument("--buy-count", type=int, default=20)
    p.add_argument("--buy-price", type=int, default=50)
    p.add_argument("--sell-price", type=int, default=1)
    p.add_argument("--execute", action="store_true")
    p.add_argument("--approval-token", default="")
    p.add_argument("--poll-iterations", type=int, default=6)
    p.add_argument("--poll-interval-s", type=float, default=2.0)
    args = p.parse_args()

    run_dir = Path(args.out_root) / args.run_id / "kalshi_demo_corrected_trade_cycle"
    run_dir.mkdir(parents=True, exist_ok=True)

    out: Dict[str, Any] = {
        "run_id": args.run_id,
        "env": os.environ.get("KALSHI_ENV", ""),
        "base_url": os.environ.get("KALSHI_DEMO_API_ROOT", ""),
        "ticker": args.ticker,
        "side": args.side,
        "buy_count": args.buy_count,
        "buy_price": args.buy_price,
        "sell_price": args.sell_price,
        "buy_notional_cents_target": args.buy_count * args.buy_price,
        "gate": _gate(args),
        "pre_user_data_timestamp": None,
        "buy_submission": None,
        "buy_order_id": None,
        "buy_filled_count": 0,
        "sell_submission": None,
        "sell_order_id": None,
        "sell_filled_count": 0,
        "polls": [],
        "final_state": "unknown",
    }

    if not out["gate"]["allowed"]:
        out["final_state"] = "blocked_by_gate"
        (run_dir / "trade_cycle.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(json.dumps(out, indent=2, sort_keys=True))
        raise SystemExit(2)

    client = KalshiRestClient(require_auth=True)

    out["pre_user_data_timestamp"] = _safe_call(client._request_json, "/exchange/user_data_timestamp", method="GET")

    buy_payload = {
        "ticker": args.ticker,
        "client_order_id": str(uuid.uuid4()),
        "type": "limit",
        "time_in_force": "immediate_or_cancel",
        "action": "buy",
        "side": args.side,
        "count": args.buy_count,
        "yes_price": args.buy_price if args.side == "yes" else None,
        "no_price": args.buy_price if args.side == "no" else None,
    }
    out["buy_payload_sanitized"] = {
        "ticker": buy_payload["ticker"],
        "type": buy_payload["type"],
        "time_in_force": buy_payload["time_in_force"],
        "action": buy_payload["action"],
        "side": buy_payload["side"],
        "count": buy_payload["count"],
        "yes_price": buy_payload["yes_price"],
        "no_price": buy_payload["no_price"],
    }

    buy_resp = _safe_call(client.create_order, buy_payload)
    out["buy_submission"] = buy_resp
    if not buy_resp.get("ok"):
        out["final_state"] = "buy_submit_failed"
        (run_dir / "trade_cycle.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(json.dumps(out, indent=2, sort_keys=True))
        raise SystemExit(2)

    b_order = (buy_resp.get("data") or {}).get("order") or {}
    b_oid = b_order.get("order_id")
    out["buy_order_id"] = b_oid
    out["buy_filled_count"] = _fp_to_int(b_order.get("fill_count_fp", 0))

    if out["buy_filled_count"] > 0:
        sell_payload = {
            "ticker": args.ticker,
            "client_order_id": str(uuid.uuid4()),
            "type": "limit",
            "time_in_force": "immediate_or_cancel",
            "action": "sell",
            "side": args.side,
            "count": out["buy_filled_count"],
            "yes_price": args.sell_price if args.side == "yes" else None,
            "no_price": args.sell_price if args.side == "no" else None,
        }
        out["sell_payload_sanitized"] = {
            "ticker": sell_payload["ticker"],
            "type": sell_payload["type"],
            "time_in_force": sell_payload["time_in_force"],
            "action": sell_payload["action"],
            "side": sell_payload["side"],
            "count": sell_payload["count"],
            "yes_price": sell_payload["yes_price"],
            "no_price": sell_payload["no_price"],
        }
        sell_resp = _safe_call(client.create_order, sell_payload)
        out["sell_submission"] = sell_resp
        if sell_resp.get("ok"):
            s_order = (sell_resp.get("data") or {}).get("order") or {}
            out["sell_order_id"] = s_order.get("order_id")
            out["sell_filled_count"] = _fp_to_int(s_order.get("fill_count_fp", 0))
    else:
        out["sell_submission"] = {"ok": False, "error": "buy_unfilled_no_position_to_flatten"}

    # Poll lifecycle surfaces
    for i in range(args.poll_iterations):
        row: Dict[str, Any] = {"poll": i, "ts": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")}
        row["user_data_timestamp"] = _safe_call(client._request_json, "/exchange/user_data_timestamp", method="GET")
        if out.get("buy_order_id"):
            row["buy_get_order"] = _safe_call(client.get_order, out["buy_order_id"])
            row["buy_fills"] = _safe_call(client.get_fills, {"order_id": out["buy_order_id"], "limit": 50})
        if out.get("sell_order_id"):
            row["sell_get_order"] = _safe_call(client.get_order, out["sell_order_id"])
            row["sell_fills"] = _safe_call(client.get_fills, {"order_id": out["sell_order_id"], "limit": 50})
        row["orders_resting"] = _safe_call(client.get_orders, {"status": "resting", "limit": 100, "ticker": args.ticker})
        row["orders_canceled"] = _safe_call(client.get_orders, {"status": "canceled", "limit": 100, "ticker": args.ticker})
        row["orders_executed"] = _safe_call(client.get_orders, {"status": "executed", "limit": 100, "ticker": args.ticker})
        row["historical_orders"] = _safe_call(client.get_historical_orders, {"ticker": args.ticker, "limit": 100})
        row["positions"] = _safe_call(client.get_positions, {"ticker": args.ticker, "limit": 50})
        out["polls"].append(row)
        time.sleep(args.poll_interval_s)

    # Heuristic final state
    final_pos = None
    try:
        pdat = out["polls"][-1]["positions"]["data"]
        plist = pdat.get("market_positions") or pdat.get("positions") or []
        if plist:
            mp = plist[0]
            final_pos = mp.get("position") or mp.get("position_fp") or mp.get("count") or mp.get("count_fp")
    except Exception:
        final_pos = None

    out["final_position_observed"] = final_pos
    if out["buy_filled_count"] <= 0:
        out["final_state"] = "buy_not_filled_safely_derisked"
    elif out["sell_submission"] and out["sell_submission"].get("ok"):
        if str(final_pos) in ("0", "0.00", "0.0000", "0.000000", "0.0"):
            out["final_state"] = "flat_confirmed"
        else:
            out["final_state"] = "sell_submitted_flat_not_confirmed"
    else:
        out["final_state"] = "sell_submit_failed"

    (run_dir / "trade_cycle.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
