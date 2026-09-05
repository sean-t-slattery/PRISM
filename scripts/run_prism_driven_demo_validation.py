#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import json
import os
import sys
import time
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterable, List, Mapping, Optional

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.prism_director.trading.prism_decision import build_prism_decision
from src.prism_kalshi_live.connectors.kalshi_rest import KalshiRestClient, KalshiRestError


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _run_id() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def _to_float(x: Any, default: float = 0.0) -> float:
    try:
        return float(str(x))
    except Exception:
        return default


def _to_int(x: Any, default: int = 0) -> int:
    try:
        return int(round(float(str(x))))
    except Exception:
        return default


def _extract_markets_from_list(raw: Mapping[str, Any]) -> List[Dict[str, Any]]:
    m = raw.get("markets") or raw.get("data") or raw.get("results") or []
    return [x for x in m if isinstance(x, dict)] if isinstance(m, list) else []


def _extract_trades(raw: Mapping[str, Any]) -> List[Dict[str, Any]]:
    m = raw.get("trades") or raw.get("data") or raw.get("results") or []
    return [x for x in m if isinstance(x, dict)] if isinstance(m, list) else []


def discover_candidates(rest: KalshiRestClient, *, max_pages: int, per_page: int, allowlist: List[str]) -> List[Dict[str, Any]]:
    if allowlist:
        out = []
        for t in allowlist:
            try:
                out.append(rest.get_market(t))
            except Exception:
                continue
        return out

    cands: List[Dict[str, Any]] = []
    cursor: Optional[str] = None
    for _ in range(max_pages):
        params: Dict[str, Any] = {"limit": per_page}
        if cursor:
            params["cursor"] = cursor
        raw = rest.list_markets(params)
        ms = _extract_markets_from_list(raw)
        if not ms:
            break
        for m in ms:
            st = str(m.get("status", "")).lower()
            if st not in {"active", "open", "initialized"}:
                continue
            yb = _to_float(m.get("yes_bid_dollars", m.get("yes_bid")), 0.0)
            nb = _to_float(m.get("no_bid_dollars", m.get("no_bid")), 0.0)
            yas = _to_float(m.get("yes_ask_size_fp", m.get("yes_ask_size", 0.0)), 0.0)
            nas = _to_float(m.get("no_ask_size_fp", m.get("no_ask_size", 0.0)), 0.0)
            if yb > 0.0 and nb > 0.0 and (yas > 0.0 or nas > 0.0):
                cands.append(m)
        cursor = raw.get("cursor") if isinstance(raw.get("cursor"), str) else None
        if not cursor:
            break

    # Prefer tighter two-sided spreads first.
    def score(m: Mapping[str, Any]) -> tuple:
        ya = _to_float(m.get("yes_ask_dollars", 1.0), 1.0)
        yb = _to_float(m.get("yes_bid_dollars", 0.0), 0.0)
        spread = max(0.0, ya - yb)
        depth = _to_float(m.get("yes_ask_size_fp", 0.0), 0.0) + _to_float(m.get("yes_bid_size_fp", 0.0), 0.0)
        return (spread, -depth)

    cands.sort(key=score)
    return cands


def mock_shadow_candidates() -> List[Dict[str, Any]]:
    return [
        {
            "ticker": "MOCK-MKT-YES",
            "status": "active",
            "yes_bid_dollars": 0.45,
            "yes_ask_dollars": 0.47,
            "no_bid_dollars": 0.53,
            "no_ask_dollars": 0.55,
            "yes_bid_size_fp": 80,
            "yes_ask_size_fp": 80,
            "no_bid_size_fp": 80,
            "no_ask_size_fp": 80,
        },
        {
            "ticker": "MOCK-MKT-NO",
            "status": "active",
            "yes_bid_dollars": 0.60,
            "yes_ask_dollars": 0.63,
            "no_bid_dollars": 0.36,
            "no_ask_dollars": 0.40,
            "yes_bid_size_fp": 50,
            "yes_ask_size_fp": 50,
            "no_bid_size_fp": 50,
            "no_ask_size_fp": 50,
        },
        {
            "ticker": "MOCK-MKT-ABSTAIN",
            "status": "active",
            "yes_bid_dollars": 0.50,
            "yes_ask_dollars": 0.52,
            "no_bid_dollars": 0.48,
            "no_ask_dollars": 0.50,
            "yes_bid_size_fp": 20,
            "yes_ask_size_fp": 20,
            "no_bid_size_fp": 20,
            "no_ask_size_fp": 20,
        },
    ]


def mock_shadow_trades(ticker: str) -> List[Dict[str, Any]]:
    if ticker == "MOCK-MKT-YES":
        return [{"side": "yes", "count": 10, "price": 0.55} for _ in range(40)] + [
            {"side": "no", "count": 3, "price": 0.45} for _ in range(10)
        ]
    if ticker == "MOCK-MKT-NO":
        return [{"side": "no", "count": 10, "price": 0.60} for _ in range(35)] + [
            {"side": "yes", "count": 2, "price": 0.40} for _ in range(10)
        ]
    return [{"side": "yes", "count": 5, "price": 0.50} for _ in range(10)] + [
        {"side": "no", "count": 5, "price": 0.50} for _ in range(10)
    ]


def gate_ok_for_execute(approval_token: str) -> tuple[bool, Dict[str, bool]]:
    del approval_token
    checks = {
        "env_demo": False,
        "write_enable": False,
        "token_match": False,
        "alpha_rebuild_read_only": False,
    }
    return False, checks


def execute_from_decision(
    *,
    rest: KalshiRestClient,
    decision: Mapping[str, Any],
    run_id: str,
    max_observe_s: int,
) -> Dict[str, Any]:
    out: Dict[str, Any] = {
        "run_id": run_id,
        "market_id": decision.get("market_id"),
        "decision": decision.get("decision"),
        "execution": "not_started",
    }

    if decision.get("decision") != "TRADE":
        out["execution"] = "skipped_no_trade"
        return out

    if not isinstance(decision.get("posterior"), Mapping):
        out["execution"] = "blocked_missing_posterior_artifact"
        return out

    decision_artifact_id = decision.get("decision_artifact_id")
    if not decision_artifact_id:
        out["execution"] = "blocked_missing_decision_artifact_id"
        return out

    rec = (decision.get("recommendation") or {})
    side = rec.get("side")
    count = int(rec.get("recommended_count") or 0)
    px = int(rec.get("max_entry_price_cents") or 0)
    ticker = str(decision.get("market_id"))

    if side not in {"yes", "no"} or count <= 0 or px <= 0:
        out["execution"] = "blocked_invalid_decision_payload"
        return out

    buy_payload = {
        "ticker": ticker,
        "client_order_id": str(uuid.uuid4()),
        "type": "limit",
        "time_in_force": "immediate_or_cancel",
        "action": "buy",
        "side": side,
        "count": count,
        "yes_price": px if side == "yes" else None,
        "no_price": px if side == "no" else None,
        "decision_artifact_id": decision_artifact_id,
    }
    buy_payload = {k: v for k, v in buy_payload.items() if v is not None}

    # The historical write call is deliberately replaced with a local refusal.
    # Keeping the payload construction below makes old diagnostic artifacts
    # interpretable, but no request is sent under the alpha-rebuild boundary.
    buy_submit = {"retired": True, "reason": "alpha_rebuild_read_only"}
    out["buy_payload"] = {k: v for k, v in buy_payload.items() if k != "client_order_id"}
    out["buy_submit"] = buy_submit

    order = (buy_submit.get("order") or buy_submit.get("data", {}).get("order") or {})
    oid = order.get("order_id")
    filled = _to_int(order.get("fill_count_fp", 0), 0)

    start = time.time()
    while oid and time.time() - start < max_observe_s:
        try:
            get_o = rest.get_order(oid)
        except Exception as e:
            get_o = {"ok": False, "error": str(e)}
        out.setdefault("polls", []).append({"t": _utc_now_iso(), "order": get_o})
        ro = (get_o.get("order") or get_o.get("data", {}).get("order") or {})
        filled = max(filled, _to_int(ro.get("fill_count_fp", 0), 0))
        if filled > 0:
            break
        time.sleep(1)

    out["buy_filled_count"] = filled

    if filled <= 0:
        out["execution"] = "buy_unfilled"
        out["post"] = {
            "positions": rest.get_positions({"ticker": ticker, "limit": 50}),
            "fills": rest.get_fills({"ticker": ticker, "limit": 50}),
        }
        return out

    # Immediate flatten.
    m = rest.get_market(ticker)
    yes_bid = _to_float(m.get("yes_bid_dollars", 0.0), 0.0)
    no_bid = _to_float(m.get("no_bid_dollars", 0.0), 0.0)
    sell_px = int(round((yes_bid if side == "yes" else no_bid) * 100.0))
    sell_px = max(1, min(99, sell_px))

    sell_payload = {
        "ticker": ticker,
        "client_order_id": str(uuid.uuid4()),
        "type": "limit",
        "time_in_force": "immediate_or_cancel",
        "action": "sell",
        "side": side,
        "count": int(filled),
        "yes_price": sell_px if side == "yes" else None,
        "no_price": sell_px if side == "no" else None,
        "decision_artifact_id": f"{decision_artifact_id}:flatten",
    }
    sell_payload = {k: v for k, v in sell_payload.items() if v is not None}
    sell_submit = {"retired": True, "reason": "alpha_rebuild_read_only"}
    out["sell_payload"] = {k: v for k, v in sell_payload.items() if k != "client_order_id"}
    out["sell_submit"] = sell_submit

    sorder = (sell_submit.get("order") or sell_submit.get("data", {}).get("order") or {})
    out["sell_filled_count"] = _to_int(sorder.get("fill_count_fp", 0), 0)
    out["post"] = {
        "positions": rest.get_positions({"ticker": ticker, "limit": 50}),
        "fills": rest.get_fills({"ticker": ticker, "limit": 50}),
    }

    # flatness
    pos = ((out["post"].get("positions") or {}).get("market_positions") or (out["post"].get("positions") or {}).get("data", {}).get("market_positions") or [])
    nonzero = False
    if isinstance(pos, list):
        for p0 in pos:
            v = _to_float(p0.get("position_fp", p0.get("position", 0.0)), 0.0)
            if abs(v) > 1e-9:
                nonzero = True
                break
    out["execution"] = "flat_or_zero_position" if not nonzero else "position_not_flat"
    return out


def main() -> None:
    p = argparse.ArgumentParser(description="PRISM-driven bounded demo validation")
    p.add_argument("--run-id", default=f"prism-driven-demo-{_run_id()}")
    p.add_argument("--out-root", default="runs")
    p.add_argument("--max-pages", type=int, default=20)
    p.add_argument("--per-page", type=int, default=200)
    p.add_argument("--max-markets", type=int, default=5)
    p.add_argument("--max-trades", type=int, default=2)
    p.add_argument("--max-notional-cents", type=int, default=500)
    p.add_argument("--approval-token", default="")
    p.add_argument("--allowlist", nargs="*", default=[])
    p.add_argument("--shadow-mock", action="store_true", help="Run shadow-mode validation using synthetic candidates/trades")
    p.add_argument("--execute", action="store_true")
    p.add_argument("--observe-seconds", type=int, default=8)
    args = p.parse_args()

    run_dir = Path(args.out_root) / args.run_id / "prism_driven_demo_validation"
    run_dir.mkdir(parents=True, exist_ok=True)

    summary: Dict[str, Any] = {
        "run_id": args.run_id,
        "ts": _utc_now_iso(),
        "execute": bool(args.execute),
        "shadow_mock": bool(args.shadow_mock),
        "max_markets": args.max_markets,
        "max_trades": args.max_trades,
        "max_notional_cents": args.max_notional_cents,
        "decisions": 0,
        "trade_decisions": 0,
        "trade_attempts": 0,
        "trade_successes": 0,
        "no_trade": 0,
        "blocked_by_gate": False,
        "gate_checks": {},
        "records": [],
    }

    if args.execute and args.shadow_mock:
        raise SystemExit("--execute cannot be combined with --shadow-mock")

    rest: Optional[KalshiRestClient] = None
    if not args.shadow_mock:
        rest = KalshiRestClient(require_auth=True)
        try:
            rest.ensure_auth()
        except Exception as e:
            summary["blocked_by_gate"] = True
            summary["error"] = f"auth_unavailable:{type(e).__name__}"
            summary["error_detail"] = str(e)
            (run_dir / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
            print(json.dumps(summary, indent=2, sort_keys=True))
            raise SystemExit(2)

    if args.execute:
        ok, checks = gate_ok_for_execute(args.approval_token)
        summary["gate_checks"] = checks
        if not ok:
            summary["blocked_by_gate"] = True
            (run_dir / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
            print(json.dumps(summary, indent=2, sort_keys=True))
            raise SystemExit(2)

    if args.shadow_mock:
        candidates = mock_shadow_candidates()[: max(1, args.max_markets)]
    else:
        assert rest is not None
        candidates = discover_candidates(rest, max_pages=args.max_pages, per_page=args.per_page, allowlist=args.allowlist)
        candidates = candidates[: max(1, args.max_markets)]

    trace_path = run_dir / "posterior_decision_trace.jsonl"
    traces: List[Dict[str, Any]] = []

    for market in candidates:
        ticker = str(market.get("ticker") or market.get("market_id") or "")
        if not ticker:
            continue
        if args.shadow_mock:
            trades_raw = {"trades": mock_shadow_trades(ticker)}
        else:
            assert rest is not None
            try:
                trades_raw = rest.get_trades(market_id=ticker, limit=200)
            except Exception as e:
                trades_raw = {"trades": [], "error": str(e)}

        decision = build_prism_decision(
            run_id=args.run_id,
            market=market,
            raw_trades=_extract_trades(trades_raw),
            policy_cfg={"max_notional_cents": args.max_notional_cents},
        )

        summary["decisions"] += 1
        if decision.get("decision") == "TRADE":
            summary["trade_decisions"] += 1
        else:
            summary["no_trade"] += 1

        rec: Dict[str, Any] = {
            "market_id": ticker,
            "decision": decision,
            "execution": None,
        }

        if args.execute and summary["trade_attempts"] < args.max_trades and decision.get("decision") == "TRADE":
            assert rest is not None
            try:
                exec_out = execute_from_decision(
                    rest=rest,
                    decision=decision,
                    run_id=f"{args.run_id}-{ticker}",
                    max_observe_s=args.observe_seconds,
                )
            except Exception as e:
                exec_out = {"execution": "error", "error": str(e)}
            rec["execution"] = exec_out
            summary["trade_attempts"] += 1
            if isinstance(exec_out, Mapping) and exec_out.get("execution") == "flat_or_zero_position":
                summary["trade_successes"] += 1

        traces.append(rec)

    with open(trace_path, "w", encoding="utf-8") as f:
        for r in traces:
            f.write(json.dumps(r, sort_keys=True) + "\n")

    # Shadow comparison table: heuristic side vs PRISM side/decision.
    comp_path = run_dir / "SHADOW_DECISION_COMPARISON_TABLE.csv"
    with open(comp_path, "w", encoding="utf-8", newline="") as cf:
        w = csv.DictWriter(
            cf,
            fieldnames=[
                "market_id",
                "heuristic_side",
                "prism_action",
                "prism_side",
                "posterior_mean_yes",
                "posterior_var",
                "edge_yes",
                "edge_no",
                "no_trade_reason",
            ],
        )
        w.writeheader()
        for r in traces:
            d = (r.get("decision") or {})
            ms = d.get("market_snapshot") or {}
            yes_ask = _to_float(ms.get("yes_ask", 1.0), 1.0)
            no_ask = _to_float(ms.get("no_ask", 1.0), 1.0)
            heuristic_side = "yes" if yes_ask <= no_ask else "no"
            post = d.get("posterior") or {}
            rec = d.get("recommendation") or {}
            w.writerow(
                {
                    "market_id": r.get("market_id"),
                    "heuristic_side": heuristic_side,
                    "prism_action": d.get("decision"),
                    "prism_side": rec.get("side"),
                    "posterior_mean_yes": post.get("mean_yes"),
                    "posterior_var": post.get("var"),
                    "edge_yes": post.get("edge_yes"),
                    "edge_no": post.get("edge_no"),
                    "no_trade_reason": d.get("no_trade_reason"),
                }
            )

    summary["records"] = [{"market_id": r.get("market_id"), "decision": (r.get("decision") or {}).get("decision"), "execution": ((r.get("execution") or {}).get("execution") if isinstance(r.get("execution"), Mapping) else None)} for r in traces]

    # hard fail-closed rule for this new architecture: if execute requested and
    # any trade attempt lacks decision payload, fail.
    if args.execute:
        for r in traces:
            d = r.get("decision")
            if not isinstance(d, Mapping) or "posterior" not in d:
                summary["blocked_by_gate"] = True
                summary["error"] = "missing_posterior_decision_artifact"
                break

    (run_dir / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    print(json.dumps(summary, indent=2, sort_keys=True))

    if args.execute and (summary.get("blocked_by_gate") or summary.get("trade_attempts", 0) == 0):
        raise SystemExit(2)


if __name__ == "__main__":
    main()
