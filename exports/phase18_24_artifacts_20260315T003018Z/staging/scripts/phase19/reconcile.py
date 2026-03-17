from __future__ import annotations

from collections import defaultdict
from typing import Any, Dict, List

from state_store import StateStore


EPS = 1e-8


def _close(a: float, b: float, eps: float = EPS) -> bool:
    return abs(float(a) - float(b)) <= eps


def reconcile_state(store: StateStore, reported_pnl: Dict[str, float] | None = None) -> Dict[str, Any]:
    reported_pnl = reported_pnl or {}
    mismatches: List[Dict[str, Any]] = []

    ledger_summary = store.read_json("ledger_summary.json", default={})
    ledger_entries = store.read_jsonl("ledger_entries.jsonl")
    position_book = store.read_json("position_book.json", default={})
    fills = store.read_jsonl("fills_journal.jsonl")

    if not ledger_summary:
        mismatches.append({"component": "ledger", "reason": "missing_ledger_summary", "explanation": "ledger_summary.json missing"})

    initial_cash = float(ledger_entries[0].get("cash_after", 0.0) - ledger_entries[0].get("cash_delta", 0.0)) if ledger_entries else float(ledger_summary.get("cash", 0.0))
    cash_calc = initial_cash + sum(float(e.get("cash_delta", 0.0)) for e in ledger_entries)
    cash_reported = float(ledger_summary.get("cash", cash_calc))
    if not _close(cash_calc, cash_reported):
        mismatches.append(
            {
                "component": "ledger.cash",
                "expected": cash_calc,
                "actual": cash_reported,
                "delta": cash_reported - cash_calc,
                "explanation": "cash mismatch: ledger summary does not equal initial + cash deltas",
            }
        )

    realized_calc = sum(float(e.get("realized_pnl_delta", 0.0)) for e in ledger_entries)
    realized_reported = float(ledger_summary.get("realized_pnl", realized_calc))
    if not _close(realized_calc, realized_reported):
        mismatches.append(
            {
                "component": "ledger.realized_pnl",
                "expected": realized_calc,
                "actual": realized_reported,
                "delta": realized_reported - realized_calc,
                "explanation": "realized pnl mismatch between ledger entries and summary",
            }
        )

    inv_calc = defaultdict(float)
    exposure_calc = defaultdict(float)
    for f in fills:
        side = str(f.get("side", "BUY")).upper()
        market_id = str(f.get("market_id", "UNKNOWN"))
        strategy_id = str(f.get("strategy_id", "UNKNOWN"))
        qty = float(f.get("qty", 0.0))
        price = float(f.get("price", 0.0))
        sign = 1.0 if side in ("BUY", "YES") else -1.0
        inv_calc[market_id] += sign * qty
        exposure_calc[strategy_id] += abs(qty * price)

    inv_book = {k: float(v) for k, v in (position_book.get("inventory_by_market", {}) or {}).items()}
    exp_book = {k: float(v) for k, v in (position_book.get("exposure_by_strategy", {}) or {}).items()}

    keys = sorted(set(inv_calc.keys()) | set(inv_book.keys()))
    for k in keys:
        if not _close(inv_calc.get(k, 0.0), inv_book.get(k, 0.0)):
            mismatches.append(
                {
                    "component": f"position.inventory[{k}]",
                    "expected": inv_calc.get(k, 0.0),
                    "actual": inv_book.get(k, 0.0),
                    "delta": inv_book.get(k, 0.0) - inv_calc.get(k, 0.0),
                    "explanation": "position inventory mismatch between fills journal and position book",
                }
            )

    keys = sorted(set(exposure_calc.keys()) | set(exp_book.keys()))
    for k in keys:
        if not _close(exposure_calc.get(k, 0.0), exp_book.get(k, 0.0)):
            mismatches.append(
                {
                    "component": f"position.exposure[{k}]",
                    "expected": exposure_calc.get(k, 0.0),
                    "actual": exp_book.get(k, 0.0),
                    "delta": exp_book.get(k, 0.0) - exposure_calc.get(k, 0.0),
                    "explanation": "strategy exposure mismatch between fills journal and position book",
                }
            )

    if "realized_pnl" in reported_pnl and not _close(float(reported_pnl["realized_pnl"]), realized_reported):
        mismatches.append(
            {
                "component": "reported.realized_pnl",
                "expected": realized_reported,
                "actual": float(reported_pnl["realized_pnl"]),
                "delta": float(reported_pnl["realized_pnl"]) - realized_reported,
                "explanation": "externally reported realized pnl does not match ledger",
            }
        )

    if "unrealized_pnl" in reported_pnl and not _close(float(reported_pnl["unrealized_pnl"]), float(ledger_summary.get("unrealized_pnl", 0.0))):
        mismatches.append(
            {
                "component": "reported.unrealized_pnl",
                "expected": float(ledger_summary.get("unrealized_pnl", 0.0)),
                "actual": float(reported_pnl["unrealized_pnl"]),
                "delta": float(reported_pnl["unrealized_pnl"]) - float(ledger_summary.get("unrealized_pnl", 0.0)),
                "explanation": "externally reported unrealized pnl does not match ledger",
            }
        )

    result = {
        "checked_at": store.now_iso(),
        "mismatch_count": len(mismatches),
        "mismatches": mismatches,
        "totals": {
            "ledger_entries": len(ledger_entries),
            "fills": len(fills),
            "inventory_markets": len(inv_calc),
            "strategy_exposures": len(exposure_calc),
        },
        "status": "PASS" if not mismatches else "FAIL",
    }
    store.atomic_write_json("reconciliation_report.json", result)
    return result
