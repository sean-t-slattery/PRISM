from __future__ import annotations

import argparse
import csv
import json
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
class ScenarioResult:
    scenario_id: str
    description: str
    mismatch_count: int
    status: str
    fills_total: int
    ledger_entries: int
    scenario_dir: str
    notes: str


def _ensure_clean(path: Path) -> None:
    if path.exists():
        shutil.rmtree(path)
    path.mkdir(parents=True, exist_ok=True)


def _write_json(path: Path, payload: Dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _scenario_normal_fill_flow(scenario_dir: Path) -> ScenarioResult:
    store = StateStore(scenario_dir)
    run_id = "phase19-scn-normal"
    session_id = "normal-session-1"

    journal = TradeFillJournal(store=store, run_id=run_id, session_id=session_id)
    journal.record_intent(
        {
            "intent_id": "normal-intent-1",
            "strategy_id": "strat-N",
            "market_id": "MKT-N-YES",
            "side": "BUY",
            "qty": 5,
            "limit_price": 0.45,
        }
    )

    fills = [
        {
            "idempotency_key": "normal-fill-1",
            "intent_id": "normal-intent-1",
            "strategy_id": "strat-N",
            "market_id": "MKT-N-YES",
            "side": "BUY",
            "qty": 3,
            "price": 0.43,
            "fee_usd": 0.03,
        },
        {
            "idempotency_key": "normal-fill-2",
            "intent_id": "normal-intent-1",
            "strategy_id": "strat-N",
            "market_id": "MKT-N-YES",
            "side": "BUY",
            "qty": 2,
            "price": 0.44,
            "fee_usd": 0.02,
        },
    ]

    resume = resume_with_fills(
        store=store,
        run_id=run_id,
        session_id=session_id,
        initial_cash=1000.0,
        replay_fills=fills,
    )

    rec = reconcile_state(store=store, reported_pnl={"realized_pnl": 0.0, "unrealized_pnl": 0.0})
    _write_json(
        scenario_dir / "scenario_result.json",
        {
            "scenario_id": "normal_fill_flow",
            "description": "Straight-through BUY fills without replay duplicates",
            "resume": resume,
            "reconciliation": rec,
        },
    )

    return ScenarioResult(
        scenario_id="normal_fill_flow",
        description="Straight-through BUY fills without replay duplicates",
        mismatch_count=int(rec["mismatch_count"]),
        status=str(rec["status"]),
        fills_total=int(rec["totals"]["fills"]),
        ledger_entries=int(rec["totals"]["ledger_entries"]),
        scenario_dir=str(scenario_dir),
        notes="Baseline restart/resume flow; no duplicate ingestion expected.",
    )


def _scenario_duplicate_replay_guard(scenario_dir: Path) -> ScenarioResult:
    store = StateStore(scenario_dir)
    run_id = "phase19-scn-dupe"

    fill = {
        "idempotency_key": "dupe-fill-1",
        "intent_id": "dupe-intent-1",
        "strategy_id": "strat-D",
        "market_id": "MKT-D-YES",
        "side": "BUY",
        "qty": 10,
        "price": 0.31,
        "fee_usd": 0.05,
    }

    first_resume = resume_with_fills(
        store=store,
        run_id=run_id,
        session_id="dupe-session-1",
        initial_cash=1000.0,
        replay_fills=[fill],
    )

    second_resume = resume_with_fills(
        store=store,
        run_id=run_id,
        session_id="dupe-session-2",
        initial_cash=1000.0,
        replay_fills=[fill],
    )

    rec = reconcile_state(store=store, reported_pnl={"realized_pnl": 0.0, "unrealized_pnl": 0.0})
    _write_json(
        scenario_dir / "scenario_result.json",
        {
            "scenario_id": "duplicate_replay_guard",
            "description": "Replay identical fill across restart boundary; dedupe should skip second apply",
            "first_resume": first_resume,
            "second_resume": second_resume,
            "reconciliation": rec,
        },
    )

    return ScenarioResult(
        scenario_id="duplicate_replay_guard",
        description="Replay identical fill across restart boundary; dedupe should skip second apply",
        mismatch_count=int(rec["mismatch_count"]),
        status=str(rec["status"]),
        fills_total=int(rec["totals"]["fills"]),
        ledger_entries=int(rec["totals"]["ledger_entries"]),
        scenario_dir=str(scenario_dir),
        notes=f"second_resume.skipped_duplicates={second_resume.get('skipped_duplicates')}",
    )


def _scenario_mixed_buy_sell_exposure(scenario_dir: Path) -> ScenarioResult:
    store = StateStore(scenario_dir)
    run_id = "phase19-scn-mixed"
    session_id = "mixed-session-1"

    journal = TradeFillJournal(store=store, run_id=run_id, session_id=session_id)
    journal.record_intent(
        {
            "intent_id": "mixed-intent-1",
            "strategy_id": "strat-M1",
            "market_id": "MKT-M-YES",
            "side": "BUY",
            "qty": 12,
            "limit_price": 0.52,
        }
    )
    journal.record_intent(
        {
            "intent_id": "mixed-intent-2",
            "strategy_id": "strat-M2",
            "market_id": "MKT-M-NO",
            "side": "SELL",
            "qty": 6,
            "limit_price": 0.58,
        }
    )

    fills = [
        {
            "idempotency_key": "mixed-fill-1",
            "intent_id": "mixed-intent-1",
            "strategy_id": "strat-M1",
            "market_id": "MKT-M-YES",
            "side": "BUY",
            "qty": 7,
            "price": 0.50,
            "fee_usd": 0.07,
        },
        {
            "idempotency_key": "mixed-fill-2",
            "intent_id": "mixed-intent-2",
            "strategy_id": "strat-M2",
            "market_id": "MKT-M-NO",
            "side": "SELL",
            "qty": 4,
            "price": 0.60,
            "fee_usd": 0.04,
        },
        {
            "idempotency_key": "mixed-fill-3",
            "intent_id": "mixed-intent-1",
            "strategy_id": "strat-M1",
            "market_id": "MKT-M-YES",
            "side": "BUY",
            "qty": 2,
            "price": 0.49,
            "fee_usd": 0.02,
        },
    ]

    resume = resume_with_fills(
        store=store,
        run_id=run_id,
        session_id=session_id,
        initial_cash=1000.0,
        replay_fills=fills,
    )

    # Add an unrealized mark to make sure non-fill ledger events survive reconciliation.
    ledger = Ledger(store=store, run_id=run_id, session_id=session_id, initial_cash=1000.0)
    ledger.apply_event(
        event_type="mark_to_market",
        unrealized_pnl_delta=0.15,
        metadata={"market_id": "MKT-M-YES", "note": "paper_only_mark"},
    )

    rec = reconcile_state(store=store, reported_pnl={"realized_pnl": 0.0, "unrealized_pnl": 0.15})
    _write_json(
        scenario_dir / "scenario_result.json",
        {
            "scenario_id": "mixed_buy_sell_exposure_changes",
            "description": "Mixed BUY and SELL fills across two strategies with exposure drift checks",
            "resume": resume,
            "reconciliation": rec,
        },
    )

    return ScenarioResult(
        scenario_id="mixed_buy_sell_exposure_changes",
        description="Mixed BUY and SELL fills across two strategies with exposure drift checks",
        mismatch_count=int(rec["mismatch_count"]),
        status=str(rec["status"]),
        fills_total=int(rec["totals"]["fills"]),
        ledger_entries=int(rec["totals"]["ledger_entries"]),
        scenario_dir=str(scenario_dir),
        notes="Contains both long and short inventory transitions plus mark-to-market ledger event.",
    )


def _write_matrix_csv(repo_root: Path, rows: List[ScenarioResult]) -> Path:
    out_path = repo_root / "PHASE19_VALIDATION_SCENARIO_MATRIX.csv"
    with out_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "scenario_id",
            "description",
            "status",
            "mismatch_count",
            "fills_total",
            "ledger_entries",
            "scenario_dir",
            "notes",
        ])
        for r in rows:
            w.writerow([
                r.scenario_id,
                r.description,
                r.status,
                r.mismatch_count,
                r.fills_total,
                r.ledger_entries,
                r.scenario_dir,
                r.notes,
            ])
    return out_path


def _write_results_md(repo_root: Path, rows: List[ScenarioResult]) -> Path:
    out_path = repo_root / "PHASE19_VALIDATION_EXPANDED_RESULTS.md"
    total_mismatches = sum(r.mismatch_count for r in rows)

    lines = [
        "# PHASE19_VALIDATION_EXPANDED_RESULTS",
        "",
        "## Scope",
        "Expanded conservative validation breadth for Phase 19 state/restart reconciliation under paper-only semantics.",
        "",
        "## Scenario Results",
        "",
        "| scenario_id | status | mismatch_count | fills_total | ledger_entries |",
        "|---|---:|---:|---:|---:|",
    ]
    for r in rows:
        lines.append(f"| {r.scenario_id} | {r.status} | {r.mismatch_count} | {r.fills_total} | {r.ledger_entries} |")

    lines += [
        "",
        f"- aggregate_mismatch_count: `{total_mismatches}`",
        f"- scenario_count: `{len(rows)}`",
        "",
        "## Artifact Locations",
    ]
    for r in rows:
        lines.append(f"- `{r.scenario_id}` → `{r.scenario_dir}`")

    lines += [
        "",
        "## Remaining Limitations (not final completion)",
        "- Validation still uses deterministic handcrafted scenarios; no randomized fuzzing or adversarial sequence generation.",
        "- Reconciliation checks ledger/position/fill consistency, but does not prove correctness of upstream strategy signal generation.",
        "- No concurrency race simulation (single-process writes only), so lock-contention failure modes remain untested.",
        "- Does not validate live exchange acknowledgements/slippage; this remains paper-only state accounting evidence.",
    ]

    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out_path


def run(repo_root: Path, reset: bool = False) -> Dict[str, Any]:
    scenarios_root = repo_root / "runs" / "phase19_state" / "scenarios"
    scenarios_root.mkdir(parents=True, exist_ok=True)

    runners = [
        ("normal_fill_flow", _scenario_normal_fill_flow),
        ("duplicate_replay_guard", _scenario_duplicate_replay_guard),
        ("mixed_buy_sell_exposure_changes", _scenario_mixed_buy_sell_exposure),
    ]

    results: List[ScenarioResult] = []
    for scenario_id, fn in runners:
        scenario_dir = scenarios_root / scenario_id
        if reset:
            _ensure_clean(scenario_dir)
        else:
            scenario_dir.mkdir(parents=True, exist_ok=True)
        results.append(fn(scenario_dir))

    matrix_csv = _write_matrix_csv(repo_root, results)
    expanded_md = _write_results_md(repo_root, results)

    return {
        "scenarios_root": str(scenarios_root),
        "scenario_results": [r.__dict__ for r in results],
        "matrix_csv": str(matrix_csv),
        "expanded_md": str(expanded_md),
    }


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Run expanded Phase 19 restart/replay reconciliation scenarios")
    p.add_argument("--repo-root", default=str(Path(__file__).resolve().parents[2]))
    p.add_argument("--reset", action="store_true", help="Delete per-scenario state before running")
    return p


def main() -> None:
    ns = build_parser().parse_args()
    out = run(repo_root=Path(ns.repo_root).resolve(), reset=ns.reset)
    print(json.dumps(out, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
