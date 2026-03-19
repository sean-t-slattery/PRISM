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


def _to_float(v: Any) -> float:
    try:
        return float(str(v))
    except Exception:
        return 0.0


def best_bid(levels: List[List[str]]) -> tuple[int, int]:
    if not levels:
        return 0, 0
    px_s, qty_s = levels[-1]
    return int(round(_to_float(px_s) * 100)), int(round(_to_float(qty_s)))


def main() -> None:
    p = argparse.ArgumentParser(description="Kalshi production shadow-mode probe (no writes)")
    p.add_argument("--run-id", default=f"kalshi-prod-shadow-{now_id()}")
    p.add_argument("--out-root", default="runs")
    p.add_argument("--market-limit", type=int, default=30)
    p.add_argument("--max-notional-cents", type=int, default=1000)
    p.add_argument("--allowlist", nargs="*", default=[])
    args = p.parse_args()

    os.environ["KALSHI_ENV"] = "prod"
    run_dir = Path(args.out_root) / args.run_id / "kalshi_prod_shadow_mode"
    run_dir.mkdir(parents=True, exist_ok=True)

    c = KalshiRestClient(require_auth=True)
    if args.allowlist:
        markets = [{"ticker": t, "status": "allowlisted"} for t in args.allowlist]
    else:
        markets = c.list_markets({"limit": args.market_limit}).get("markets") or []
    candidates = []
    for m in markets:
        if not isinstance(m, dict):
            continue
        t = m.get("ticker")
        if not t:
            continue
        try:
            ob = c.get_orderbook(market_id=t).get("orderbook_fp", {})
        except Exception:
            continue
        yes = ob.get("yes_dollars") or []
        no = ob.get("no_dollars") or []
        yb_c, yb_q = best_bid(yes)
        nb_c, nb_q = best_bid(no)
        if yb_c > 0 and nb_c > 0 and nb_c < 100:
            buy_yes = 100 - nb_c
            sell_yes = yb_c
            qty = min(yb_q, nb_q, args.max_notional_cents // max(buy_yes, 1))
            if qty >= 1:
                candidates.append({
                    "ticker": t,
                    "mode": "shadow_yes_cycle",
                    "buy_price_cents": buy_yes,
                    "sell_price_cents": sell_yes,
                    "spread_cents": buy_yes - sell_yes,
                    "count": int(qty),
                    "hypothetical_notional_cents": int(qty) * int(buy_yes),
                    "status": m.get("status"),
                    "title": m.get("title"),
                })
    candidates.sort(key=lambda x: (x["spread_cents"], -x["count"]))
    out = {
        "run_id": args.run_id,
        "env": "prod",
        "base_url": c.base_url,
        "writes_executed": False,
        "market_limit": args.market_limit,
        "max_notional_cents": args.max_notional_cents,
        "candidate_count": len(candidates),
        "candidates": candidates[:10],
    }
    (run_dir / "shadow_mode.json").write_text(json.dumps(out, indent=2, sort_keys=True) + "\n")
    print(json.dumps(out, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
