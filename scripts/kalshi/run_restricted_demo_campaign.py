#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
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


def _best_bid_cents(levels: List[List[str]]) -> tuple[int, int]:
    if not levels:
        return 0, 0
    px_s, qty_s = levels[-1]
    return int(round(_to_float(px_s) * 100)), int(round(_to_float(qty_s)))


def select_candidate(client: KalshiRestClient, allowlist: List[str], max_notional_cents: int, max_count_per_cycle: int) -> Dict[str, Any] | None:
    best = None
    for ticker in allowlist:
        try:
            ob = client.get_orderbook(market_id=ticker).get("orderbook_fp", {})
        except Exception:
            continue
        yes_levels = ob.get("yes_dollars") or []
        no_levels = ob.get("no_dollars") or []
        yb_c, yb_q = _best_bid_cents(yes_levels)
        nb_c, nb_q = _best_bid_cents(no_levels)

        # candidate mode YES: buy yes by crossing no-bid, sell yes into yes-bid
        if yb_c > 0 and nb_c > 0 and nb_c < 100:
            buy_c = 100 - nb_c
            sell_c = yb_c
            qty_cap = min(nb_q, yb_q)
            if buy_c > 0 and qty_cap > 0:
                max_cnt = max_notional_cents // buy_c
                cnt = int(min(qty_cap, max_cnt, max_count_per_cycle))
                if cnt >= 1:
                    spread = buy_c - sell_c
                    cand = {
                        "ticker": ticker,
                        "side": "yes",
                        "buy_price": buy_c,
                        "sell_price": sell_c,
                        "count": cnt,
                        "spread_cents": spread,
                        "score": (spread, -cnt),
                    }
                    if best is None or cand["score"] < best["score"]:
                        best = cand
    return best


def main() -> None:
    from src.prism_director.alpha_rebuild.write_boundary import assert_legacy_write_entrypoint_retired

    assert_legacy_write_entrypoint_retired("scripts/kalshi/run_restricted_demo_campaign.py")
    p = argparse.ArgumentParser(description="Run repeated bounded demo campaign with dynamic fillable market selection")
    p.add_argument("--run-id", default=f"kalshi-demo-restricted-campaign-{now_id()}")
    p.add_argument("--out-root", default="runs")
    p.add_argument("--cycles", type=int, default=3)
    p.add_argument("--max-notional-cents", type=int, default=1000)
    p.add_argument("--approval-token", required=True)
    p.add_argument("--allowlist", nargs="+", required=True)
    p.add_argument("--max-count-per-cycle", type=int, default=10)
    p.add_argument("--resume", action="store_true")
    args = p.parse_args()

    if os.environ.get("KALSHI_ENV", "").strip().lower() != "demo":
        raise SystemExit("KALSHI_ENV must be demo")

    run_dir = Path(args.out_root) / args.run_id / "restricted_demo_campaign"
    run_dir.mkdir(parents=True, exist_ok=True)
    summary_fp = run_dir / "campaign_summary.json"

    if args.resume and summary_fp.exists():
        summary = json.loads(summary_fp.read_text())
    else:
        summary = {
            "run_id": args.run_id,
            "cycles_target": args.cycles,
            "max_notional_cents": args.max_notional_cents,
            "max_count_per_cycle": args.max_count_per_cycle,
            "allowlist": args.allowlist,
            "cycles": [],
            "all_pass": True,
        }

    completed = len(summary.get("cycles", []))
    client = KalshiRestClient(require_auth=True)

    for idx in range(completed + 1, args.cycles + 1):
        cand = select_candidate(client, args.allowlist, args.max_notional_cents, args.max_count_per_cycle)
        if not cand:
            rec = {"cycle": idx, "ok": False, "reason": "no_fillable_candidate"}
            summary["cycles"].append(rec)
            summary["all_pass"] = False
            break

        rid = f"{args.run_id}-c{idx}"
        cmd = [
            "python3",
            "scripts/kalshi/run_demo_websocket_fill_cycle.py",
            "--run-id",
            rid,
            "--ticker",
            cand["ticker"],
            "--side",
            cand["side"],
            "--count",
            str(cand["count"]),
            "--buy-type",
            "limit",
            "--sell-type",
            "limit",
            "--buy-time-in-force",
            "immediate_or_cancel",
            "--sell-time-in-force",
            "immediate_or_cancel",
            "--buy-price",
            str(cand["buy_price"]),
            "--sell-price",
            str(cand["sell_price"]),
            "--execute",
            "--approval-token",
            args.approval_token,
            "--observe-seconds",
            "6",
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True)
        rec: Dict[str, Any] = {
            "cycle": idx,
            "candidate": cand,
            "run_id": rid,
            "returncode": proc.returncode,
        }
        try:
            out = json.loads(proc.stdout)
        except Exception:
            out = {"parse_error": True, "stdout_tail": proc.stdout[-1000:]}
        rec["result"] = {
            "final_state": out.get("final_state"),
            "buy_filled": (out.get("buy") or {}).get("filled_count_observed"),
            "sell_filled": (out.get("sell") or {}).get("initial_fill_count"),
            "ws_connected": (out.get("ws_probe") or {}).get("connected"),
        }

        flat = None
        try:
            mps = (((out.get("post") or {}).get("positions") or {}).get("data") or {}).get("market_positions") or []
            flat = all(abs(float(str(p.get("position_fp", "0")))) < 1e-9 for p in mps)
        except Exception:
            flat = None
        rec["result"]["flat_post"] = flat
        rec["ok"] = bool(
            proc.returncode == 0
            and rec["result"].get("buy_filled", 0)
            and rec["result"].get("sell_filled", 0)
            and flat is True
        )

        summary["cycles"].append(rec)
        summary["all_pass"] = bool(summary.get("all_pass", True) and rec["ok"])
        summary_fp.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")

        if not rec["ok"]:
            break
        time.sleep(1)

    summary["cycles_completed"] = len(summary.get("cycles", []))
    summary_fp.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    print(json.dumps(summary, indent=2, sort_keys=True))

    if not summary.get("all_pass"):
        raise SystemExit(2)


if __name__ == "__main__":
    main()
