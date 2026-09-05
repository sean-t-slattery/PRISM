#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import re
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


def _best_bid(levels: List[List[str]]) -> tuple[int, int]:
    if not levels:
        return 0, 0
    px_s, qty_s = levels[-1]
    return int(round(_to_float(px_s) * 100)), int(round(_to_float(qty_s)))


def _extract_error_code(err_text: str | None) -> str | None:
    if not err_text:
        return None
    m = re.search(r'"code"\s*:\s*"([a-zA-Z0-9_\-]+)"', str(err_text))
    return m.group(1) if m else None


def _is_blocklist_worthy(final_state: str | None, err_code: str | None) -> bool:
    if err_code in {
        "exchange_is_paused",
        "market_is_paused",
        "market_closed",
        "market_not_open",
        "not_found",
        "invalid_parameters",
    }:
        return True
    if final_state in {"buy_submit_failed", "sell_submit_failed", "buy_unfilled"}:
        return True
    return False


def discover_candidates(client: KalshiRestClient, max_pages: int = 20, per_page: int = 200) -> List[Dict[str, Any]]:
    cur = None
    cands: List[Dict[str, Any]] = []
    for _ in range(max_pages):
        params: Dict[str, Any] = {"limit": per_page}
        if cur:
            params["cursor"] = cur
        raw = client.list_markets(params)
        markets = raw.get("markets") or []
        if not markets:
            break
        for m in markets:
            if not isinstance(m, dict):
                continue
            if str(m.get("status", "")).lower() not in {"active", "open", "initialized"}:
                continue
            yb = _to_float(m.get("yes_bid_dollars"))
            nb = _to_float(m.get("no_bid_dollars"))
            if not (yb > 0 and nb > 0 and yb < 1 and nb < 1):
                continue
            t = m.get("ticker")
            if not t:
                continue
            try:
                ob = client.get_orderbook(market_id=t).get("orderbook_fp", {})
            except Exception:
                continue
            y_levels = ob.get("yes_dollars") or []
            n_levels = ob.get("no_dollars") or []
            yb_c, yq = _best_bid(y_levels)
            nb_c, nq = _best_bid(n_levels)
            if yb_c <= 0 or nb_c <= 0 or nb_c >= 100:
                continue
            qty_cap = min(yq, nq)
            if qty_cap <= 0:
                continue
            buy_c = 100 - nb_c
            sell_c = yb_c
            cands.append(
                {
                    "ticker": t,
                    "side": "yes",
                    "buy_price": buy_c,
                    "sell_price": sell_c,
                    "qty_cap": qty_cap,
                    "spread_cents": buy_c - sell_c,
                    "status": m.get("status"),
                    "title": m.get("title"),
                }
            )
        cur = raw.get("cursor")
        if not cur:
            break
    # narrowest spread then deepest
    cands.sort(key=lambda x: (x["spread_cents"], -x["qty_cap"]))
    return cands


def run_cycle(run_id: str, cand: Dict[str, Any], count: int, approval_token: str) -> Dict[str, Any]:
    cmd = [
        "python3",
        "scripts/kalshi/run_demo_websocket_fill_cycle.py",
        "--run-id",
        run_id,
        "--ticker",
        cand["ticker"],
        "--side",
        cand["side"],
        "--count",
        str(count),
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
        approval_token,
        "--observe-seconds",
        "6",
    ]
    p = subprocess.run(cmd, capture_output=True, text=True, env=os.environ.copy())
    out: Dict[str, Any] = {"cmd": cmd, "returncode": p.returncode}
    try:
        obj = json.loads(p.stdout)
    except Exception:
        obj = {"parse_error": True, "stdout_tail": p.stdout[-2000:]}
    buy_err = ((obj.get("buy") or {}).get("submit") or {}).get("error")
    sell_err = ((obj.get("sell") or {}).get("submit") or {}).get("error")
    out["result"] = {
        "final_state": obj.get("final_state"),
        "buy_filled": (obj.get("buy") or {}).get("filled_count_observed"),
        "sell_filled": (obj.get("sell") or {}).get("initial_fill_count"),
        "ws_connected": (obj.get("ws_probe") or {}).get("connected"),
        "buy_submit_error": buy_err,
        "buy_error_code": _extract_error_code(buy_err),
        "sell_submit_error": sell_err,
        "sell_error_code": _extract_error_code(sell_err),
    }
    flat = None
    try:
        mps = (((obj.get("post") or {}).get("positions") or {}).get("data") or {}).get("market_positions") or []
        flat = all(abs(float(str(p0.get("position_fp", "0")))) < 1e-9 for p0 in mps)
    except Exception:
        flat = None
    out["result"]["flat_post"] = flat
    out["ok"] = bool(p.returncode == 0 and out["result"].get("buy_filled", 0) and out["result"].get("sell_filled", 0) and flat is True)
    if p.stderr.strip():
        out["stderr"] = p.stderr[-2000:]
    return out


def main() -> None:
    from src.prism_director.alpha_rebuild.write_boundary import assert_legacy_write_entrypoint_retired

    assert_legacy_write_entrypoint_retired("scripts/kalshi/run_unrestricted_demo_ladder.py")
    p = argparse.ArgumentParser(description="Unrestricted-demo progressive expansion ladder")
    p.add_argument("--run-id", default=f"kalshi-demo-unrestricted-ladder-{now_id()}")
    p.add_argument("--out-root", default="runs")
    p.add_argument("--approval-token", required=True)
    p.add_argument("--max-pages", type=int, default=20)
    p.add_argument("--max-candidate-attempts", type=int, default=5)
    args = p.parse_args()

    if os.environ.get("KALSHI_ENV", "").strip().lower() != "demo":
        raise SystemExit("KALSHI_ENV must be demo")

    run_dir = Path(args.out_root) / args.run_id / "unrestricted_demo_ladder"
    run_dir.mkdir(parents=True, exist_ok=True)

    client = KalshiRestClient(require_auth=True)

    rungs = [
        {"id": "A_universe_open_small", "cycles": 3, "max_notional_cents": 1000, "max_count": 2, "min_success": 2},
        {"id": "B_universe_open_medium", "cycles": 3, "max_notional_cents": 3000, "max_count": 5, "min_success": 2},
        {"id": "C_universe_open_large", "cycles": 3, "max_notional_cents": 5000, "max_count": 8, "min_success": 2},
    ]

    summary: Dict[str, Any] = {
        "run_id": args.run_id,
        "rungs": [],
        "overall_pass": True,
        "unique_tickers": [],
    }
    used_tickers: set[str] = set()
    blocked_tickers: Dict[str, str] = {}

    for rung in rungs:
        r = {"id": rung["id"], "params": rung, "cycles": [], "pass": False}
        success = 0
        for i in range(1, rung["cycles"] + 1):
            cycle_success = False
            attempts = 0
            failure_reason = "cycle_failed_after_attempts"

            while attempts < args.max_candidate_attempts:
                attempts += 1
                cands = discover_candidates(client, max_pages=args.max_pages)
                cands = [c for c in cands if c.get("ticker") not in blocked_tickers]
                if not cands:
                    failure_reason = "no_candidate_after_blocklist"
                    break

                # prefer ticker diversity when available
                untraded = [c for c in cands if c.get("ticker") not in used_tickers]
                cand = untraded[0] if untraded else cands[0]

                buy_c = int(cand["buy_price"])
                max_cnt_by_notional = max(1, rung["max_notional_cents"] // max(buy_c, 1))
                count = int(min(rung["max_count"], cand["qty_cap"], max_cnt_by_notional))
                if count < 1:
                    blocked_tickers[cand["ticker"]] = "count_below_one"
                    r["cycles"].append({
                        "cycle": i,
                        "attempt": attempts,
                        "ok": False,
                        "reason": "count_below_one",
                        "candidate": cand,
                    })
                    failure_reason = "count_below_one"
                    continue

                rid = f"{args.run_id}-{rung['id']}-c{i}-a{attempts}"
                out = run_cycle(rid, cand, count, args.approval_token)
                out["cycle"] = i
                out["attempt"] = attempts
                out["candidate"] = cand
                out["count"] = count
                r["cycles"].append(out)

                if out.get("ok"):
                    success += 1
                    used_tickers.add(cand["ticker"])
                    cycle_success = True
                    break

                final_state = str((out.get("result") or {}).get("final_state") or "")
                err_code = (out.get("result") or {}).get("buy_error_code") or (out.get("result") or {}).get("sell_error_code")
                if _is_blocklist_worthy(final_state, err_code):
                    blocked_tickers[cand["ticker"]] = str(err_code or final_state or "failure")
                    out["failure_action"] = "blocklist_and_rotate_candidate"
                    failure_reason = str(err_code or final_state or "failure")
                    continue

                # soft retry with smaller size for non-hard failures
                retry_count = max(1, count // 2)
                if retry_count < count and attempts < args.max_candidate_attempts:
                    attempts += 1
                    rid2 = f"{rid}-retry"
                    out2 = run_cycle(rid2, cand, retry_count, args.approval_token)
                    out2["cycle"] = i
                    out2["attempt"] = attempts
                    out2["candidate"] = cand
                    out2["count"] = retry_count
                    out2["retry"] = True
                    r["cycles"].append(out2)
                    if out2.get("ok"):
                        success += 1
                        used_tickers.add(cand["ticker"])
                        cycle_success = True
                        break
                    final_state2 = str((out2.get("result") or {}).get("final_state") or "")
                    err_code2 = (out2.get("result") or {}).get("buy_error_code") or (out2.get("result") or {}).get("sell_error_code")
                    if _is_blocklist_worthy(final_state2, err_code2):
                        blocked_tickers[cand["ticker"]] = str(err_code2 or final_state2 or "retry_failure")
                    failure_reason = str(err_code2 or final_state2 or "retry_failure")
                    continue

                blocked_tickers[cand["ticker"]] = str(err_code or final_state or "non_retryable_failure")
                failure_reason = str(err_code or final_state or "non_retryable_failure")

            if not cycle_success:
                r["cycles"].append({
                    "cycle": i,
                    "ok": False,
                    "reason": failure_reason,
                    "attempts": attempts,
                })
            time.sleep(1)

        r["success_count"] = success
        r["pass"] = success >= rung["min_success"]
        summary["rungs"].append(r)
        summary["overall_pass"] = bool(summary["overall_pass"] and r["pass"])

    summary["unique_tickers"] = sorted(used_tickers)
    summary["unique_ticker_count"] = len(used_tickers)
    summary["blocked_tickers"] = blocked_tickers
    if summary["unique_ticker_count"] < 2:
        summary["overall_pass"] = False
        summary["note"] = "insufficient ticker diversity"

    (run_dir / "ladder_summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    print(json.dumps(summary, indent=2, sort_keys=True))

    if not summary["overall_pass"]:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
