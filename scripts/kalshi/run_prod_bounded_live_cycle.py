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


def fp_int(x: Any) -> int:
    try:
        return int(round(float(str(x))))
    except Exception:
        return 0


def safe(fn, *a, **kw):
    try:
        return {"ok": True, "data": fn(*a, **kw)}
    except Exception as e:
        return {"ok": False, "error": str(e)}


def main() -> None:
    from src.prism_director.alpha_rebuild.write_boundary import assert_legacy_write_entrypoint_retired

    assert_legacy_write_entrypoint_retired("scripts/kalshi/run_prod_bounded_live_cycle.py")
    p = argparse.ArgumentParser(description="One bounded production live cycle (buy then flatten)")
    p.add_argument("--run-id", default=f"kalshi-live-bounded-cycle-{now_id()}")
    p.add_argument("--out-root", default="runs")
    p.add_argument("--ticker", required=True)
    p.add_argument("--side", default="yes", choices=["yes", "no"])
    p.add_argument("--count", type=int, default=1)
    p.add_argument("--buy-price", type=int, required=True)
    p.add_argument("--sell-price", type=int, required=True)
    p.add_argument("--execute", action="store_true")
    p.add_argument("--approval-token", default="")
    p.add_argument("--max-notional-cents", type=int, default=100)
    p.add_argument("--observe-seconds", type=int, default=10)
    args = p.parse_args()

    os.environ["KALSHI_ENV"] = "prod"

    run_dir = Path(args.out_root) / args.run_id / "kalshi_prod_bounded_live_cycle"
    run_dir.mkdir(parents=True, exist_ok=True)

    checks = {
        "env_prod": os.environ.get("KALSHI_ENV", "").strip().lower() == "prod",
        "write_enable": os.environ.get("KALSHI_LIVE_WRITE_ENABLE", "0") == "1",
        "execute": bool(args.execute),
        "token_match": bool(os.environ.get("KALSHI_LIVE_WRITE_APPROVAL_TOKEN", "")) and args.approval_token == os.environ.get("KALSHI_LIVE_WRITE_APPROVAL_TOKEN", ""),
        "bounded_notional": args.count * args.buy_price <= args.max_notional_cents,
    }

    out: Dict[str, Any] = {
        "run_id": args.run_id,
        "ticker": args.ticker,
        "side": args.side,
        "count": args.count,
        "buy_price": args.buy_price,
        "sell_price": args.sell_price,
        "buy_notional_cents": args.count * args.buy_price,
        "gate_checks": checks,
        "pre": {},
        "buy": {},
        "sell": {},
        "polls": [],
        "final_state": "unknown",
    }

    if not all(checks.values()):
        out["final_state"] = "blocked_by_gate"
        (run_dir / "cycle.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n")
        print(json.dumps(out, indent=2, sort_keys=True))
        raise SystemExit(2)

    c = KalshiRestClient(require_auth=True)

    out["pre"]["balance"] = safe(c.get_portfolio_balance)
    out["pre"]["positions"] = safe(c.get_positions, {"ticker": args.ticker, "limit": 50})

    buy_payload = {
        "ticker": args.ticker,
        "client_order_id": str(uuid.uuid4()),
        "type": "limit",
        "time_in_force": "immediate_or_cancel",
        "action": "buy",
        "side": args.side,
        "count": args.count,
        "yes_price": args.buy_price if args.side == "yes" else None,
        "no_price": args.buy_price if args.side == "no" else None,
    }
    out["buy"]["payload"] = {k: v for k, v in buy_payload.items() if k != "client_order_id" and v is not None}
    out["buy"]["submit"] = safe(c.create_order, buy_payload)
    if not out["buy"]["submit"]["ok"]:
        out["final_state"] = "buy_submit_failed"
        (run_dir / "cycle.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n")
        print(json.dumps(out, indent=2, sort_keys=True))
        raise SystemExit(2)

    b_order = (out["buy"]["submit"]["data"] or {}).get("order", {})
    b_oid = b_order.get("order_id")
    out["buy"]["order_id"] = b_oid
    out["buy"]["initial_fill_count"] = fp_int(b_order.get("fill_count_fp", 0))

    iters = max(1, int(args.observe_seconds / 2))
    for i in range(iters):
        poll = {"idx": i, "ts": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")}
        if b_oid:
            poll["buy_get_order"] = safe(c.get_order, b_oid)
            poll["buy_fills"] = safe(c.get_fills, {"order_id": b_oid, "limit": 100})
        poll["positions"] = safe(c.get_positions, {"ticker": args.ticker, "limit": 50})
        out["polls"].append(poll)
        time.sleep(2)

    buy_filled = out["buy"]["initial_fill_count"]
    if b_oid and out["polls"]:
        last = out["polls"][-1]
        go = ((last.get("buy_get_order") or {}).get("data") or {}).get("order") or {}
        buy_filled = max(buy_filled, fp_int(go.get("fill_count_fp", 0)))
    out["buy"]["filled_count_observed"] = int(buy_filled)

    if buy_filled <= 0:
        out["final_state"] = "buy_unfilled"
        out["post"] = {
            "positions": safe(c.get_positions, {"ticker": args.ticker, "limit": 50}),
            "balance": safe(c.get_portfolio_balance),
        }
        (run_dir / "cycle.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n")
        print(json.dumps(out, indent=2, sort_keys=True))
        raise SystemExit(3)

    sell_payload = {
        "ticker": args.ticker,
        "client_order_id": str(uuid.uuid4()),
        "type": "limit",
        "time_in_force": "immediate_or_cancel",
        "action": "sell",
        "side": args.side,
        "count": int(buy_filled),
        "yes_price": args.sell_price if args.side == "yes" else None,
        "no_price": args.sell_price if args.side == "no" else None,
    }
    out["sell"]["payload"] = {k: v for k, v in sell_payload.items() if k != "client_order_id" and v is not None}
    out["sell"]["submit"] = safe(c.create_order, sell_payload)

    if out["sell"]["submit"].get("ok"):
        s_order = (out["sell"]["submit"]["data"] or {}).get("order") or {}
        out["sell"]["order_id"] = s_order.get("order_id")
        out["sell"]["initial_fill_count"] = fp_int(s_order.get("fill_count_fp", 0))

    out["post"] = {
        "positions": safe(c.get_positions, {"ticker": args.ticker, "limit": 50}),
        "balance": safe(c.get_portfolio_balance),
        "orders": safe(c.get_orders, {"ticker": args.ticker, "limit": 30}),
        "fills": safe(c.get_fills, {"limit": 100}),
    }

    pos_data = (out["post"]["positions"].get("data") or {}) if out["post"]["positions"].get("ok") else {}
    plist = pos_data.get("market_positions") or pos_data.get("positions") or []
    pos_nonzero = False
    for pitem in plist if isinstance(plist, list) else []:
        v = pitem.get("position") or pitem.get("position_fp") or pitem.get("count") or pitem.get("count_fp")
        try:
            if abs(float(str(v))) > 1e-9:
                pos_nonzero = True
        except Exception:
            pass
    out["final_state"] = "flat_or_zero_position" if not pos_nonzero else "position_not_flat"

    (run_dir / "cycle.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n")
    print(json.dumps(out, indent=2, sort_keys=True))

    if out["final_state"] != "flat_or_zero_position":
        raise SystemExit(4)


if __name__ == "__main__":
    main()
