from __future__ import annotations

import argparse
import csv
import json
import random
import shutil
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List

THIS_DIR = Path(__file__).resolve().parent
if str(THIS_DIR) not in sys.path:
    sys.path.insert(0, str(THIS_DIR))

from ledger import Ledger
from reconcile import reconcile_state
from restart_resume import resume_with_fills
from state_store import StateStore
from trade_fill_journal import TradeFillJournal


@dataclass
class ScenarioOutcome:
    scenario_id: str
    category: str
    description: str
    status: str
    mismatch_count: int
    fills_total: int
    ledger_entries: int
    skipped_duplicates: int
    restart_events: int
    notes: str
    scenario_dir: str


def _clean(path: Path) -> None:
    if path.exists():
        shutil.rmtree(path)
    path.mkdir(parents=True, exist_ok=True)


def _emit(store: StateStore, out_dir: Path, payload: Dict[str, Any]) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "scenario_result.json").write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _base_fill(intent_id: str, strategy_id: str, market_id: str, side: str, qty: int, price: float, key: str) -> Dict[str, Any]:
    return {
        "idempotency_key": key,
        "intent_id": intent_id,
        "strategy_id": strategy_id,
        "market_id": market_id,
        "side": side,
        "qty": qty,
        "price": price,
        "fee_usd": round(qty * 0.001, 4),
    }


def _scenario_duplicate_burst(sdir: Path) -> ScenarioOutcome:
    store = StateStore(sdir)
    run_id = "phase19-adv-dupe-burst"
    intent = "intent-dupe-burst"
    fill = _base_fill(intent, "strat-A", "MKT-A", "BUY", 5, 0.41, "dup-key-1")

    first = resume_with_fills(store, run_id, "sess-1", 1000.0, [fill, fill, fill])
    second = resume_with_fills(store, run_id, "sess-2", 1000.0, [fill])
    rec = reconcile_state(store, reported_pnl={"realized_pnl": 0.0, "unrealized_pnl": 0.0})

    _emit(store, sdir, {"first": first, "second": second, "reconciliation": rec})
    return ScenarioOutcome(
        scenario_id="adv_duplicate_burst_replay",
        category="dedupe",
        description="Burst duplicate replay across session boundary",
        status=rec["status"],
        mismatch_count=int(rec["mismatch_count"]),
        fills_total=int(rec["totals"]["fills"]),
        ledger_entries=int(rec["totals"]["ledger_entries"]),
        skipped_duplicates=int(first.get("skipped_duplicates", 0)) + int(second.get("skipped_duplicates", 0)),
        restart_events=1,
        notes="Only first unique fill should persist.",
        scenario_dir=str(sdir),
    )


def _scenario_interleaved_sessions(sdir: Path) -> ScenarioOutcome:
    store = StateStore(sdir)
    run_id = "phase19-adv-interleave"

    seq1 = [_base_fill("i1", "strat-I1", "MKT-I", "BUY", 3, 0.4, "ik-1"), _base_fill("i2", "strat-I1", "MKT-I", "BUY", 2, 0.42, "ik-2")]
    seq2 = [_base_fill("i3", "strat-I2", "MKT-I", "SELL", 1, 0.6, "ik-3"), _base_fill("i4", "strat-I2", "MKT-I", "SELL", 2, 0.58, "ik-4")]

    r1 = resume_with_fills(store, run_id, "alpha", 1000.0, [seq1[0]])
    r2 = resume_with_fills(store, run_id, "beta", 1000.0, [seq2[0]])
    r3 = resume_with_fills(store, run_id, "alpha-2", 1000.0, [seq1[1], seq2[1]])

    rec = reconcile_state(store, reported_pnl={"realized_pnl": 0.0, "unrealized_pnl": 0.0})
    _emit(store, sdir, {"runs": [r1, r2, r3], "reconciliation": rec})
    return ScenarioOutcome(
        scenario_id="adv_interleaved_multi_session",
        category="interleaving",
        description="Interleaved session replay simulating concurrent-like sequence overlap",
        status=rec["status"],
        mismatch_count=int(rec["mismatch_count"]),
        fills_total=int(rec["totals"]["fills"]),
        ledger_entries=int(rec["totals"]["ledger_entries"]),
        skipped_duplicates=0,
        restart_events=2,
        notes="Sequence order interleaving preserved with consistent reconciliation.",
        scenario_dir=str(sdir),
    )


def _scenario_fuzzed_orders(sdir: Path, seed: int = 1901) -> ScenarioOutcome:
    store = StateStore(sdir)
    run_id = "phase19-adv-fuzz"
    random.seed(seed)
    fills: List[Dict[str, Any]] = []
    for i in range(20):
        side = "BUY" if random.random() < 0.55 else "SELL"
        qty = random.randint(1, 6)
        price = round(random.uniform(0.2, 0.8), 2)
        fills.append(_base_fill(f"fz-intent-{i}", f"strat-F{(i%3)+1}", f"MKT-F{(i%2)+1}", side, qty, price, f"fz-key-{i}"))

    # replay in chunks with repeated chunk to stress idempotency index
    a = resume_with_fills(store, run_id, "fuzz-1", 1000.0, fills[:10])
    b = resume_with_fills(store, run_id, "fuzz-2", 1000.0, fills[8:15])  # overlap includes duplicates
    c = resume_with_fills(store, run_id, "fuzz-3", 1000.0, fills[15:])

    rec = reconcile_state(store, reported_pnl={"realized_pnl": 0.0, "unrealized_pnl": 0.0})
    _emit(store, sdir, {"seed": seed, "runs": [a, b, c], "reconciliation": rec})
    return ScenarioOutcome(
        scenario_id="adv_fuzzed_fill_sequence",
        category="fuzz",
        description="Randomized fill stream with overlap-replay to stress dedupe and position/accounting consistency",
        status=rec["status"],
        mismatch_count=int(rec["mismatch_count"]),
        fills_total=int(rec["totals"]["fills"]),
        ledger_entries=int(rec["totals"]["ledger_entries"]),
        skipped_duplicates=int(a.get("skipped_duplicates", 0)) + int(b.get("skipped_duplicates", 0)) + int(c.get("skipped_duplicates", 0)),
        restart_events=2,
        notes=f"Seed={seed}",
        scenario_dir=str(sdir),
    )


def _scenario_restart_mark_cycles(sdir: Path) -> ScenarioOutcome:
    store = StateStore(sdir)
    run_id = "phase19-adv-restart-mark"

    steps = []
    for n in range(3):
        fill = _base_fill(f"rm-intent-{n}", "strat-R", "MKT-R", "BUY", 2 + n, 0.35 + (0.01 * n), f"rm-key-{n}")
        steps.append(resume_with_fills(store, run_id, f"rm-session-{n}", 1000.0, [fill]))
        ledger = Ledger(store=store, run_id=run_id, session_id=f"rm-session-{n}", initial_cash=1000.0)
        ledger.apply_event("mark_to_market", unrealized_pnl_delta=0.05 * (n + 1), metadata={"cycle": n})

    rec = reconcile_state(store, reported_pnl={"realized_pnl": 0.0, "unrealized_pnl": 0.3})
    _emit(store, sdir, {"steps": steps, "reconciliation": rec})
    return ScenarioOutcome(
        scenario_id="adv_restart_mark_cycles",
        category="restart",
        description="Multi-restart sequence with mark-to-market events between resumes",
        status=rec["status"],
        mismatch_count=int(rec["mismatch_count"]),
        fills_total=int(rec["totals"]["fills"]),
        ledger_entries=int(rec["totals"]["ledger_entries"]),
        skipped_duplicates=sum(int(s.get("skipped_duplicates", 0)) for s in steps),
        restart_events=3,
        notes="Includes mark events and restart boundaries.",
        scenario_dir=str(sdir),
    )


def _scenario_failure_path_recovery(sdir: Path) -> ScenarioOutcome:
    store = StateStore(sdir)
    run_id = "phase19-adv-failure-recovery"

    # first attempt injects malformed payload separately, then confirms recovery via valid replay.
    malformed = {"intent_id": "bad-1", "strategy_id": "strat-X", "market_id": "MKT-X", "side": "BUY", "qty": 2, "price": 0.5}
    valid = _base_fill("ok-1", "strat-X", "MKT-X", "BUY", 2, 0.5, "fx-key-1")

    malformed_error = ""
    try:
        resume_with_fills(store, run_id, "fx-malformed", 1000.0, [malformed])
    except Exception as exc:  # intentional adversarial path
        malformed_error = str(exc)

    first = resume_with_fills(store, run_id, "fx-1", 1000.0, [valid])
    second = resume_with_fills(store, run_id, "fx-2", 1000.0, [valid])

    rec = reconcile_state(store, reported_pnl={"realized_pnl": 0.0, "unrealized_pnl": 0.0})
    _emit(store, sdir, {"first": first, "second": second, "malformed_error": malformed_error, "reconciliation": rec})
    return ScenarioOutcome(
        scenario_id="adv_failure_path_recovery",
        category="failure-path",
        description="Malformed event rejection and recovery replay without double-booking",
        status=rec["status"],
        mismatch_count=int(rec["mismatch_count"]),
        fills_total=int(rec["totals"]["fills"]),
        ledger_entries=int(rec["totals"]["ledger_entries"]),
        skipped_duplicates=int(first.get("skipped_duplicates", 0)) + int(second.get("skipped_duplicates", 0)),
        restart_events=1,
        notes=f"Malformed error observed: {malformed_error}",
        scenario_dir=str(sdir),
    )


def _scenario_cross_market_netting(sdir: Path) -> ScenarioOutcome:
    store = StateStore(sdir)
    run_id = "phase19-adv-cross-market"
    fills = [
        _base_fill("cm-1", "strat-C1", "MKT-C-YES", "BUY", 4, 0.47, "cm-key-1"),
        _base_fill("cm-2", "strat-C1", "MKT-C-NO", "SELL", 3, 0.53, "cm-key-2"),
        _base_fill("cm-3", "strat-C2", "MKT-C-ALT", "BUY", 5, 0.31, "cm-key-3"),
        _base_fill("cm-4", "strat-C2", "MKT-C-ALT", "SELL", 2, 0.66, "cm-key-4"),
    ]
    run = resume_with_fills(store, run_id, "cm-session", 1000.0, fills)
    rec = reconcile_state(store, reported_pnl={"realized_pnl": 0.0, "unrealized_pnl": 0.0})
    _emit(store, sdir, {"run": run, "reconciliation": rec})
    return ScenarioOutcome(
        scenario_id="adv_cross_market_inventory_consistency",
        category="inventory",
        description="Cross-market long/short mixes with multi-strategy exposure checks",
        status=rec["status"],
        mismatch_count=int(rec["mismatch_count"]),
        fills_total=int(rec["totals"]["fills"]),
        ledger_entries=int(rec["totals"]["ledger_entries"]),
        skipped_duplicates=int(run.get("skipped_duplicates", 0)),
        restart_events=0,
        notes="Checks inventory and exposure consistency across market ids.",
        scenario_dir=str(sdir),
    )


def run(repo_root: Path, reset: bool = False) -> Dict[str, Any]:
    out_root = repo_root / "runs" / "phase19_state" / "adversarial"
    if reset:
        _clean(out_root)
    else:
        out_root.mkdir(parents=True, exist_ok=True)

    scenarios = [
        _scenario_duplicate_burst,
        _scenario_interleaved_sessions,
        _scenario_fuzzed_orders,
        _scenario_restart_mark_cycles,
        _scenario_failure_path_recovery,
        _scenario_cross_market_netting,
    ]

    outcomes: List[ScenarioOutcome] = []
    for fn in scenarios:
        sdir = out_root / fn.__name__.replace("_scenario_", "")
        if sdir.exists() and reset:
            shutil.rmtree(sdir)
        sdir.mkdir(parents=True, exist_ok=True)
        outcomes.append(fn(sdir))

    result_csv = repo_root / "PHASE19_ADVERSARIAL_SCENARIO_RESULTS.csv"
    with result_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "scenario_id",
            "category",
            "description",
            "status",
            "mismatch_count",
            "fills_total",
            "ledger_entries",
            "skipped_duplicates",
            "restart_events",
            "notes",
            "scenario_dir",
        ])
        for o in outcomes:
            w.writerow([
                o.scenario_id,
                o.category,
                o.description,
                o.status,
                o.mismatch_count,
                o.fills_total,
                o.ledger_entries,
                o.skipped_duplicates,
                o.restart_events,
                o.notes,
                o.scenario_dir,
            ])

    total_mismatch = sum(o.mismatch_count for o in outcomes)
    payload = {
        "scenario_count": len(outcomes),
        "total_mismatch_count": total_mismatch,
        "all_pass": all(o.status == "PASS" for o in outcomes),
        "results_csv": str(result_csv),
        "outcomes": [o.__dict__ for o in outcomes],
    }
    (out_root / "summary.json").write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return payload


def main() -> None:
    p = argparse.ArgumentParser(description="Run Phase 19 adversarial/fuzzed scenario pack")
    p.add_argument("--repo-root", default=str(Path(__file__).resolve().parents[2]))
    p.add_argument("--reset", action="store_true")
    ns = p.parse_args()
    print(json.dumps(run(Path(ns.repo_root).resolve(), reset=ns.reset), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
