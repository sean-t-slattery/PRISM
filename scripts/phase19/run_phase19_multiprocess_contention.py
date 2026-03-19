from __future__ import annotations

import argparse
import csv
import json
import multiprocessing as mp
import os
import shutil
import time
from pathlib import Path
from typing import Any, Dict, List

from reconcile import reconcile_state
from restart_resume import resume_with_fills
from state_store import StateStore


def _mk_fill(fid: str, intent: str, strategy: str, market: str, side: str, qty: int, price: float) -> Dict[str, Any]:
    return {
        "idempotency_key": fid,
        "intent_id": intent,
        "strategy_id": strategy,
        "market_id": market,
        "side": side,
        "qty": qty,
        "price": price,
        "fee_usd": round(qty * 0.001, 4),
    }


def _serial_expectation(fills: List[Dict[str, Any]]) -> Dict[str, Any]:
    seen = set()
    expected_cash = 1000.0
    expected_fills = 0
    for f in fills:
        fid = str(f.get("idempotency_key") or "")
        if not fid or fid in seen:
            continue
        seen.add(fid)
        side = str(f.get("side", "BUY")).upper()
        qty = float(f.get("qty", 0.0))
        price = float(f.get("price", 0.0))
        fee = float(f.get("fee_usd", 0.0))
        expected_cash += (-qty * price - fee) if side in ("BUY", "YES") else (qty * price - fee)
        expected_fills += 1
    return {"expected_cash": expected_cash, "expected_fills": expected_fills, "expected_unique_ids": len(seen)}


def _worker(root: str, run_id: str, session_id: str, fills: List[Dict[str, Any]], crash_after: int | None = None, hold_lock_s: float = 0.0) -> Dict[str, Any]:
    store = StateStore(root)
    if hold_lock_s > 0:
        try:
            with store.interprocess_lock(timeout_s=0.5):
                time.sleep(hold_lock_s)
        except Exception:
            pass

    applied_batch = []
    if crash_after is None:
        return resume_with_fills(store, run_id, session_id, 1000.0, fills, lock_timeout_s=0.5, max_retries=5)

    # crash/restart simulation: apply first N then abrupt process exit
    first = fills[:crash_after]
    second = fills[crash_after:]
    a = resume_with_fills(store, run_id, session_id + "-precrash", 1000.0, first, lock_timeout_s=0.5, max_retries=5)
    applied_batch.append(a)
    os._exit(0)  # intentional abrupt exit (simulates crash before remaining events)
    # unreachable, but kept for clarity
    # return resume_with_fills(store, run_id, session_id + "-postcrash", 1000.0, second)


def _run_scenario(repo_root: Path, scenario_id: str, worker_payloads: List[Dict[str, Any]], post_replay: List[Dict[str, Any]] | None = None) -> Dict[str, Any]:
    root = repo_root / "runs" / "phase19_state" / "contention" / scenario_id
    if root.exists():
        shutil.rmtree(root)
    root.mkdir(parents=True, exist_ok=True)

    run_id = f"phase19-contention-{scenario_id}"
    procs: List[mp.Process] = []
    manager = mp.Manager()
    out = manager.list()

    def runner(payload: Dict[str, Any]) -> None:
        try:
            res = _worker(
                str(root),
                run_id,
                payload.get("session_id", "w"),
                payload.get("fills", []),
                payload.get("crash_after"),
                payload.get("hold_lock_s", 0.0),
            )
            out.append({"session_id": payload.get("session_id"), "result": res, "status": "ok"})
        except Exception as exc:
            out.append({"session_id": payload.get("session_id"), "status": "error", "error": str(exc)})

    for wp in worker_payloads:
        p = mp.Process(target=runner, args=(wp,))
        p.start()
        procs.append(p)

    for p in procs:
        p.join()

    # optional replay after crash/partial writes
    replay_result = None
    if post_replay:
        replay_result = resume_with_fills(StateStore(root), run_id, "recovery-replay", 1000.0, post_replay, lock_timeout_s=0.5, max_retries=5)

    store = StateStore(root)
    rec = reconcile_state(store, reported_pnl={"realized_pnl": 0.0, "unrealized_pnl": store.read_json("ledger_summary.json", {}).get("unrealized_pnl", 0.0)})

    all_fills = []
    for wp in worker_payloads:
        all_fills.extend(wp.get("fills", []))
    if post_replay:
        all_fills.extend(post_replay)

    exp = _serial_expectation(all_fills)
    ledger = store.read_json("ledger_summary.json", default={})

    invariants = {
        "cash_matches_serial_expectation": abs(float(ledger.get("cash", 0.0)) - float(exp["expected_cash"])) <= 1e-8,
        "fills_match_unique_ids": rec.get("totals", {}).get("fills", -1) == exp["expected_unique_ids"],
        "reconciliation_pass": rec.get("status") == "PASS",
    }

    payload = {
        "scenario_id": scenario_id,
        "root": str(root),
        "worker_count": len(worker_payloads),
        "workers": list(out),
        "replay_result": replay_result,
        "reconciliation": rec,
        "serial_expectation": exp,
        "ledger_summary": ledger,
        "invariants": invariants,
        "status": "PASS" if all(invariants.values()) else "FAIL",
    }
    (root / "scenario_result.json").write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return payload


def run(repo_root: Path) -> Dict[str, Any]:
    base = [
        _mk_fill("ctn-1", "i1", "strat-C", "MKT-C", "BUY", 2, 0.41),
        _mk_fill("ctn-2", "i2", "strat-C", "MKT-C", "SELL", 1, 0.57),
        _mk_fill("ctn-3", "i3", "strat-C2", "MKT-D", "BUY", 3, 0.33),
    ]
    dup = [_mk_fill("ctn-2", "i2", "strat-C", "MKT-C", "SELL", 1, 0.57)]
    malformed = [{"intent_id": "bad", "market_id": "MKT-Z", "side": "BUY", "qty": 1, "price": 0.4}]

    scenarios: List[Dict[str, Any]] = []

    scenarios.append(
        _run_scenario(
            repo_root,
            "simultaneous_overlapping_writes",
            [
                {"session_id": "w1", "fills": base},
                {"session_id": "w2", "fills": base[:2] + dup},
                {"session_id": "w3", "fills": [base[2], base[0]]},
            ],
        )
    )

    scenarios.append(
        _run_scenario(
            repo_root,
            "lock_race_timeout_retry",
            [
                {"session_id": "hold", "fills": [], "hold_lock_s": 1.0},
                {"session_id": "race1", "fills": [base[0], base[1], dup[0]]},
                {"session_id": "race2", "fills": [base[2], base[1]]},
            ],
        )
    )

    scenarios.append(
        _run_scenario(
            repo_root,
            "duplicate_replay_under_pressure",
            [
                {"session_id": "d1", "fills": [base[0], dup[0], dup[0]]},
                {"session_id": "d2", "fills": [dup[0], base[1], base[2]]},
            ],
        )
    )

    scenarios.append(
        _run_scenario(
            repo_root,
            "malformed_under_contention",
            [
                {"session_id": "m1", "fills": malformed + [base[0], base[1]]},
                {"session_id": "m2", "fills": [base[2], dup[0]]},
            ],
        )
    )

    crash_base = [
        _mk_fill("cr-1", "c1", "strat-R", "MKT-R", "BUY", 2, 0.49),
        _mk_fill("cr-2", "c2", "strat-R", "MKT-R", "SELL", 1, 0.62),
        _mk_fill("cr-3", "c3", "strat-R2", "MKT-S", "BUY", 1, 0.29),
    ]
    scenarios.append(
        _run_scenario(
            repo_root,
            "crash_restart_partial_write_recovery",
            [
                {"session_id": "crasher", "fills": crash_base, "crash_after": 2},
                {"session_id": "peer", "fills": [crash_base[1], crash_base[2]]},
            ],
            post_replay=crash_base,
        )
    )

    out_csv = repo_root / "Phase 19" / "PHASE19_MULTIPROCESS_CONTENTION_RESULTS.csv"
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    with out_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["scenario_id", "status", "reconciliation_status", "mismatch_count", "cash_match", "fills_match", "root"])
        for s in scenarios:
            inv = s["invariants"]
            w.writerow([
                s["scenario_id"],
                s["status"],
                s["reconciliation"].get("status"),
                s["reconciliation"].get("mismatch_count"),
                inv.get("cash_matches_serial_expectation"),
                inv.get("fills_match_unique_ids"),
                s["root"],
            ])

    summary = {
        "scenario_count": len(scenarios),
        "all_pass": all(s["status"] == "PASS" for s in scenarios),
        "results_csv": str(out_csv),
        "scenarios": scenarios,
    }
    out_json = repo_root / "runs" / "phase19_state" / "contention" / "summary.json"
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return summary


def main() -> None:
    p = argparse.ArgumentParser(description="Run true multiprocess contention harness for phase19 state path")
    p.add_argument("--repo-root", default=str(Path(__file__).resolve().parents[2]))
    args = p.parse_args()
    print(json.dumps(run(Path(args.repo_root).resolve()), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
