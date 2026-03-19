#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.prism_kalshi_live.connectors.kalshi_rest import KalshiRestClient


def now_id() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def _pick_market(raw: Dict[str, Any]) -> str | None:
    markets = raw.get("markets") or raw.get("data") or raw.get("results") or []
    if not isinstance(markets, list):
        return None
    for m in markets:
        if isinstance(m, dict):
            mid = m.get("ticker") or m.get("market_id") or m.get("id")
            if mid:
                return str(mid)
    return None


def main() -> None:
    p = argparse.ArgumentParser(description="Kalshi demo read-only smoke")
    p.add_argument("--run-id", default=f"kalshi-demo-readonly-{now_id()}")
    p.add_argument("--out-root", default="runs")
    p.add_argument("--market-id", default=None)
    args = p.parse_args()

    if os.environ.get("KALSHI_ENV", "").strip().lower() != "demo":
        raise SystemExit("KALSHI_ENV must be demo")

    run_dir = Path(args.out_root) / args.run_id / "kalshi_demo_read_only"
    run_dir.mkdir(parents=True, exist_ok=True)

    client = KalshiRestClient(require_auth=True)

    evidence: Dict[str, Any] = {
        "run_id": args.run_id,
        "env": "demo",
        "base_url": client.base_url,
        "checks": [],
    }

    ok_all = True

    # 1) account/balance
    try:
        bal = client.get_portfolio_balance()
        evidence["checks"].append({"name": "portfolio_balance", "endpoint": "/portfolio/balance", "ok": True, "response_keys": sorted(list(bal.keys()))[:20]})
    except Exception as exc:
        ok_all = False
        evidence["checks"].append({"name": "portfolio_balance", "endpoint": "/portfolio/balance", "ok": False, "error": str(exc)})

    # 2) market list lookup
    sel_market = args.market_id
    markets = {}
    try:
        markets = client.list_markets({"path": "/markets", "status": "open", "limit": 20})
        sel_market = sel_market or _pick_market(markets)
        evidence["checks"].append({"name": "markets_lookup", "endpoint": "/markets", "ok": True, "selected_market": sel_market})
    except Exception as exc:
        ok_all = False
        evidence["checks"].append({"name": "markets_lookup", "endpoint": "/markets", "ok": False, "error": str(exc)})

    # 3) orderbook for selected market when available
    if sel_market:
        try:
            ob = client.get_orderbook(market_id=sel_market)
            evidence["checks"].append({
                "name": "orderbook_lookup",
                "endpoint": f"/markets/{sel_market}/orderbook",
                "ok": True,
                "response_keys": sorted(list(ob.keys()))[:20],
            })
        except Exception as exc:
            ok_all = False
            evidence["checks"].append({
                "name": "orderbook_lookup",
                "endpoint": f"/markets/{sel_market}/orderbook",
                "ok": False,
                "error": str(exc),
            })
    else:
        ok_all = False
        evidence["checks"].append({"name": "orderbook_lookup", "ok": False, "reason": "no_market_found_from_markets_endpoint"})

    evidence["all_checks_pass"] = ok_all
    (run_dir / "read_only_smoke.json").write_text(json.dumps(evidence, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(evidence, indent=2, sort_keys=True))
    if not ok_all:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
