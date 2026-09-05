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


def ws_probe(ticker: str) -> Dict[str, Any]:
    """Best-effort websocket readiness probe (non-invasive)."""
    out = {"attempted": True, "connected": False, "error": None, "note": ""}
    try:
        import websocket  # type: ignore

        # best-effort known-ish demo ws URL; if unavailable, record and continue.
        url = os.environ.get("KALSHI_DEMO_WS_URL", "wss://demo-api.kalshi.co/trade-api/ws/v2")
        ws = websocket.create_connection(url, timeout=5)
        out["connected"] = True
        # avoid heavy subscriptions; send minimal ping-like payload if accepted
        try:
            ws.send(json.dumps({"id": 1, "cmd": "subscribe", "params": {"channels": ["orderbook_delta"], "market_tickers": [ticker]}}))
            msg = ws.recv()
            out["sample_msg"] = str(msg)[:300]
            out["note"] = "public market websocket reachable"
        except Exception as e:
            out["note"] = f"connected but subscribe sample failed: {e}"
        ws.close()
    except Exception as e:
        out["error"] = str(e)
        out["note"] = "websocket user-event capture unavailable in this harness; fallback to REST+local capture"
    return out


def main() -> None:
    from src.prism_director.alpha_rebuild.write_boundary import assert_legacy_write_entrypoint_retired

    assert_legacy_write_entrypoint_retired("scripts/kalshi/run_demo_websocket_fill_cycle.py")
    p = argparse.ArgumentParser(description="One websocket-assisted bounded demo fill cycle (buy then flatten if filled)")
    p.add_argument("--run-id", default=f"kalshi-demo-ws-fill-rerun-{now_id()}")
    p.add_argument("--out-root", default="runs")
    p.add_argument("--ticker", required=True)
    p.add_argument("--side", default="no", choices=["yes", "no"])
    p.add_argument("--count", type=int, default=10)
    p.add_argument("--buy-type", default="limit", choices=["limit", "market"])
    p.add_argument("--sell-type", default="limit", choices=["limit", "market"])
    p.add_argument("--buy-time-in-force", default="immediate_or_cancel", choices=["fill_or_kill", "good_till_canceled", "immediate_or_cancel"])
    p.add_argument("--sell-time-in-force", default="immediate_or_cancel", choices=["fill_or_kill", "good_till_canceled", "immediate_or_cancel"])
    p.add_argument("--buy-price", type=int, default=99)
    p.add_argument("--sell-price", type=int, default=1)
    p.add_argument("--execute", action="store_true")
    p.add_argument("--approval-token", default="")
    p.add_argument("--observe-seconds", type=int, default=20)
    args = p.parse_args()

    run_dir = Path(args.out_root) / args.run_id / "kalshi_demo_ws_fill_cycle"
    run_dir.mkdir(parents=True, exist_ok=True)

    approx_notional = args.count * args.buy_price if args.buy_type == "limit" else 1000
    checks = {
        "env_demo": os.environ.get("KALSHI_ENV", "").strip().lower() == "demo",
        "write_enable": os.environ.get("KALSHI_DEMO_WRITE_ENABLE", "0") == "1",
        "execute": bool(args.execute),
        "token_match": bool(os.environ.get("KALSHI_DEMO_WRITE_APPROVAL_TOKEN", "")) and args.approval_token == os.environ.get("KALSHI_DEMO_WRITE_APPROVAL_TOKEN", ""),
        "bounded_notional": approx_notional <= 1000,
    }

    out: Dict[str, Any] = {
        "run_id": args.run_id,
        "ticker": args.ticker,
        "side": args.side,
        "count": args.count,
        "buy_type": args.buy_type,
        "sell_type": args.sell_type,
        "buy_price": args.buy_price,
        "sell_price": args.sell_price,
        "buy_notional_cents": (args.count * args.buy_price) if args.buy_type == "limit" else 1000,
        "gate_checks": checks,
        "ws_probe": ws_probe(args.ticker),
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

    out["pre"]["user_data_timestamp"] = safe(c._request_json, "/exchange/user_data_timestamp", method="GET")
    out["pre"]["positions"] = safe(c.get_positions, {"ticker": args.ticker, "limit": 50})

    buy_payload = {
        "ticker": args.ticker,
        "client_order_id": str(uuid.uuid4()),
        "type": args.buy_type,
        "time_in_force": args.buy_time_in_force if args.buy_type == "limit" else "fill_or_kill",
        "action": "buy",
        "side": args.side,
        "count": args.count if args.buy_type == "limit" else None,
        "yes_price": args.buy_price if (args.side == "yes" and args.buy_type == "limit") else None,
        "no_price": args.buy_price if (args.side == "no" and args.buy_type == "limit") else None,
        "buy_max_cost": 1000 if args.buy_type == "market" else None,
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

    # observe window
    iters = max(1, int(args.observe_seconds / 2))
    for i in range(iters):
        poll = {"idx": i, "ts": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")}
        poll["user_data_timestamp"] = safe(c._request_json, "/exchange/user_data_timestamp", method="GET")
        if b_oid:
            poll["buy_get_order"] = safe(c.get_order, b_oid)
            poll["buy_fills"] = safe(c.get_fills, {"order_id": b_oid, "limit": 100})
        poll["positions"] = safe(c.get_positions, {"ticker": args.ticker, "limit": 50})
        out["polls"].append(poll)
        time.sleep(2)

    # infer filled qty from best available source
    buy_filled = out["buy"]["initial_fill_count"]
    if b_oid:
        last = out["polls"][-1]
        go = ((last.get("buy_get_order") or {}).get("data") or {}).get("order") or {}
        buy_filled = max(buy_filled, fp_int(go.get("fill_count_fp", 0)))
        fills = ((last.get("buy_fills") or {}).get("data") or {}).get("fills") or []
        if isinstance(fills, list) and fills:
            buy_filled = max(buy_filled, sum(fp_int(f.get("count", f.get("count_fp", 0))) for f in fills))
    out["buy"]["filled_count_observed"] = int(buy_filled)

    if buy_filled <= 0:
        # cleanup: cancel/decrease bounded
        if b_oid:
            out["buy"]["cancel_attempt"] = safe(c.cancel_order, b_oid)
            if not out["buy"]["cancel_attempt"].get("ok"):
                out["buy"]["decrease_attempt"] = safe(c.decrease_order, b_oid, args.count)
        out["final_state"] = "buy_unfilled_safely_derisked"
        out["post"] = {
            "positions": safe(c.get_positions, {"ticker": args.ticker, "limit": 50}),
            "user_data_timestamp": safe(c._request_json, "/exchange/user_data_timestamp", method="GET"),
        }
        (run_dir / "cycle.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n")
        print(json.dumps(out, indent=2, sort_keys=True))
        raise SystemExit(3)

    # immediate sell-to-flatten
    sell_payload = {
        "ticker": args.ticker,
        "client_order_id": str(uuid.uuid4()),
        "type": args.sell_type,
        "time_in_force": args.sell_time_in_force if args.sell_type == "limit" else "fill_or_kill",
        "action": "sell",
        "side": args.side,
        "count": int(buy_filled),
        "yes_price": args.sell_price if (args.side == "yes" and args.sell_type == "limit") else None,
        "no_price": args.sell_price if (args.side == "no" and args.sell_type == "limit") else None,
    }
    out["sell"]["payload"] = {k: v for k, v in sell_payload.items() if k != "client_order_id" and v is not None}
    out["sell"]["submit"] = safe(c.create_order, sell_payload)
    if out["sell"]["submit"].get("ok"):
        s_order = (out["sell"]["submit"]["data"] or {}).get("order") or {}
        s_oid = s_order.get("order_id")
        out["sell"]["order_id"] = s_oid
        out["sell"]["initial_fill_count"] = fp_int(s_order.get("fill_count_fp", 0))
        # short observe
        for i in range(5):
            poll = {"sell_idx": i, "ts": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")}
            if s_oid:
                poll["sell_get_order"] = safe(c.get_order, s_oid)
                poll["sell_fills"] = safe(c.get_fills, {"order_id": s_oid, "limit": 100})
            poll["positions"] = safe(c.get_positions, {"ticker": args.ticker, "limit": 50})
            out.setdefault("sell_polls", []).append(poll)
            time.sleep(2)

    out["post"] = {
        "positions": safe(c.get_positions, {"ticker": args.ticker, "limit": 50}),
        "orders_resting": safe(c.get_orders, {"ticker": args.ticker, "status": "resting", "limit": 100}),
        "fills": safe(c.get_fills, {"limit": 100}),
        "user_data_timestamp": safe(c._request_json, "/exchange/user_data_timestamp", method="GET"),
    }

    # final state heuristic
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


if __name__ == "__main__":
    main()
