#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.prism_kalshi_live.connectors.kalshi_rest import KalshiRestClient


def now_id() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def safe(fn, *a, **kw):
    try:
        return {"ok": True, "data": fn(*a, **kw)}
    except Exception as e:
        return {"ok": False, "error": str(e)}


def pick_market(raw: Dict[str, Any]) -> str | None:
    markets = raw.get("markets") or []
    if not isinstance(markets, list):
        return None
    for m in markets:
        if not isinstance(m, dict):
            continue
        if str(m.get("status", "")).lower() not in {"active", "open", "initialized"}:
            continue
        t = m.get("ticker")
        if t:
            return str(t)
    return None


def main() -> None:
    p = argparse.ArgumentParser(description="Kalshi production read-only verification")
    p.add_argument("--run-id", default=f"kalshi-prod-readonly-{now_id()}")
    p.add_argument("--out-root", default="runs")
    args = p.parse_args()

    os.environ["KALSHI_ENV"] = "prod"
    run_dir = Path(args.out_root) / args.run_id / "kalshi_prod_read_only"
    run_dir.mkdir(parents=True, exist_ok=True)

    c = KalshiRestClient(require_auth=True)
    out: Dict[str, Any] = {
        "run_id": args.run_id,
        "env": "prod",
        "base_url": c.base_url,
    }
    out["balance"] = safe(c.get_portfolio_balance)
    out["positions"] = safe(c.get_positions, {"limit": 50})
    out["orders"] = safe(c.get_orders, {"limit": 50})
    out["user_data_timestamp"] = safe(c._request_json, "/exchange/user_data_timestamp", method="GET")
    out["markets"] = safe(c.list_markets, {"limit": 20})
    sel = None
    if out["markets"].get("ok"):
        sel = pick_market(out["markets"]["data"])
    out["selected_market"] = sel
    if sel:
        out["orderbook"] = safe(c.get_orderbook, market_id=sel)

    (run_dir / "prod_read_only_verification.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n")
    print(json.dumps(out, indent=2, sort_keys=True))

    if not out["balance"].get("ok"):
        raise SystemExit(2)


if __name__ == "__main__":
    main()
