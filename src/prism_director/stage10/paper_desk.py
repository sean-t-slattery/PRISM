from __future__ import annotations

import json
import math
import os
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from typing import Any, Dict, List, Tuple

import base64
import pandas as pd

try:
    import matplotlib.pyplot as plt
except Exception:  # pragma: no cover
    plt = None


@dataclass
class Phase10PaperDeskConfig:
    stage3_run_id: str
    runs_root: str = "runs"
    starting_capital: float = 300.0
    max_contracts_per_trade: int = 25
    replay_fraction: float = 0.7
    reserve_cash_floor_usd: float = 180.0
    max_concurrent_positions: int = 4
    settlement_lag_trades: int = 4


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _load_backtest(run_root: str) -> pd.DataFrame:
    candidates = [
        os.path.join(run_root, "stage7", "BACKTEST_RESULTS.csv"),
        os.path.join(run_root, "stage7_research", "BACKTEST_RESULTS.csv"),
    ]
    for path in candidates:
        if os.path.exists(path):
            try:
                df = pd.read_csv(path)
            except Exception:
                continue
            if not df.empty:
                return df

    # Fallback: derive a paper backtest stream from stage6 resolved scoring.
    s6_path = os.path.join(run_root, "stage6", "BENCHMARK_COMPARISON_TABLES.csv")
    if os.path.exists(s6_path):
        s6 = pd.read_csv(s6_path)
        if not s6.empty and {"market_id", "y", "p_final"}.issubset(s6.columns):
            rows: List[Dict[str, Any]] = []
            for _, r in s6.iterrows():
                p = float(r.get("p_final", 0.5))
                y = int(r.get("y", 0))
                action = "YES" if p >= 0.5 else "NO"
                payout = 1.0 if ((action == "YES" and y == 1) or (action == "NO" and y == 0)) else 0.0
                entry = p if action == "YES" else (1.0 - p if action == "NO" else 0.0)
                rows.append(
                    {
                        "market_id": str(r.get("market_id")),
                        "y": y,
                        "p_final": p,
                        "action": action,
                        "entry_price_assumed": float(max(0.0, min(1.0, entry))),
                        "payout": payout,
                        "fee": 0.0,
                    }
                )
            df = pd.DataFrame(rows)
            if not df.empty:
                return df

    raise RuntimeError(
        "Phase10 requires Stage7 backtest or Stage6 scoring to construct paper replay stream"
    )


def _validate_inputs(cfg: Phase10PaperDeskConfig, bt: pd.DataFrame) -> None:
    required = {"market_id", "action", "entry_price_assumed", "payout"}
    missing = required - set(bt.columns)
    if missing:
        raise RuntimeError(f"Stage7 backtest missing required columns: {sorted(missing)}")
    if cfg.starting_capital <= 0:
        raise RuntimeError("starting_capital must be > 0")
    if cfg.max_contracts_per_trade <= 0:
        raise RuntimeError("max_contracts_per_trade must be > 0")
    if cfg.reserve_cash_floor_usd < 0:
        raise RuntimeError("reserve_cash_floor_usd must be >= 0")
    if cfg.reserve_cash_floor_usd >= cfg.starting_capital:
        raise RuntimeError("reserve_cash_floor_usd must be < starting_capital")
    if cfg.max_concurrent_positions <= 0:
        raise RuntimeError("max_concurrent_positions must be > 0")
    if cfg.settlement_lag_trades <= 0:
        raise RuntimeError("settlement_lag_trades must be > 0")


def _qty_for_trade(cash: float, entry_price: float, max_contracts: int) -> int:
    px = float(max(entry_price, 0.01))
    affordable = int(math.floor(cash / px))
    return max(0, min(max_contracts, affordable))


def _simulate_book(
    df: pd.DataFrame,
    *,
    start_cash: float,
    max_contracts: int,
    reserve_floor: float,
    max_concurrent_positions: int,
    settlement_lag_trades: int,
    segment: str,
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    cash = float(start_cash)
    records: List[Dict[str, Any]] = []
    states: List[Dict[str, Any]] = []

    realized = 0.0
    gross_cost = 0.0
    fees = 0.0

    open_positions: List[Dict[str, Any]] = []

    for i, row in df.reset_index(drop=True).iterrows():
        matured = [p for p in open_positions if (i - int(p["open_step"])) >= settlement_lag_trades]
        for p in matured:
            settle = float(p["qty"]) * float(p["payout_per_contract"])
            cash += settle
            open_positions.remove(p)

        mkt = str(row.get("market_id", f"unknown_{i}"))
        action = str(row.get("action", "HOLD"))
        entry = float(row.get("entry_price_assumed", 0.5))
        payout = float(row.get("payout", 0.0))
        fee = float(row.get("fee", 0.0))

        qty = 0
        status = "skipped"
        trade_cost = 0.0
        settle = 0.0
        trade_pnl = 0.0

        if action != "HOLD":
            if len(open_positions) >= int(max_concurrent_positions):
                status = "blocked_max_concurrency"
            else:
                px_plus_fee = entry + fee
                px_safe = float(max(px_plus_fee, 0.01))
                max_qty_reserve = int(math.floor(max(cash - reserve_floor, 0.0) / px_safe))
                qty = max(0, min(max_contracts, max_qty_reserve))
                if qty > 0:
                    trade_cost = qty * px_plus_fee
                    projected_cash = cash - trade_cost
                    if projected_cash < reserve_floor - 1e-9:
                        qty = 0
                        trade_cost = 0.0
                        status = "blocked_reserve_floor"
                    else:
                        cash = projected_cash
                        gross_cost += qty * entry
                        fees += qty * fee
                        open_positions.append(
                            {
                                "open_step": i,
                                "qty": qty,
                                "payout_per_contract": payout,
                                "entry_price": entry,
                                "fee_per_contract": fee,
                            }
                        )
                        status = "executed"
                else:
                    status = "blocked_reserve_floor"

        records.append(
            {
                "segment": segment,
                "trade_idx": i,
                "market_id": mkt,
                "action": action,
                "qty": qty,
                "entry_price": entry,
                "payout_per_contract": payout,
                "fee_per_contract": fee,
                "gross_cost": round(trade_cost, 6),
                "settlement": round(settle, 6),
                "trade_pnl": round(trade_pnl, 6),
                "cash_after": round(cash, 6),
                "status": status,
                "open_positions_after": int(len(open_positions)),
                "reserve_floor_usd": float(reserve_floor),
                "timestamp_utc": _utc_now_iso(),
            }
        )

        settled_notional = 0.0
        if matured:
            for p in matured:
                settle_i = float(p["qty"]) * float(p["payout_per_contract"])
                cost_i = float(p["qty"]) * (float(p["entry_price"]) + float(p["fee_per_contract"]))
                settled_notional += settle_i
                realized += settle_i - cost_i

        states.append(
            {
                "segment": segment,
                "step": i,
                "cash": round(cash, 6),
                "realized_pnl": round(realized, 6),
                "gross_cost": round(gross_cost, 6),
                "fees": round(fees, 6),
                "open_positions": int(len(open_positions)),
                "settlements_released": round(settled_notional, 6),
            }
        )

    if open_positions:
        tail_settlement = 0.0
        tail_realized = 0.0
        for p in list(open_positions):
            settle_i = float(p["qty"]) * float(p["payout_per_contract"])
            cost_i = float(p["qty"]) * (float(p["entry_price"]) + float(p["fee_per_contract"]))
            tail_settlement += settle_i
            tail_realized += settle_i - cost_i
            cash += settle_i
            open_positions.remove(p)
        realized += tail_realized
        states.append(
            {
                "segment": segment,
                "step": int(len(df)),
                "cash": round(cash, 6),
                "realized_pnl": round(realized, 6),
                "gross_cost": round(gross_cost, 6),
                "fees": round(fees, 6),
                "open_positions": 0,
                "settlements_released": round(tail_settlement, 6),
            }
        )

    if records:
        rec_df = pd.DataFrame(records)
        rec_df["trade_pnl"] = rec_df.apply(
            lambda r: round(float(r["qty"]) * (float(r["payout_per_contract"]) - float(r["entry_price"]) - float(r["fee_per_contract"])), 6)
            if r["status"] == "executed"
            else 0.0,
            axis=1,
        )
    else:
        rec_df = pd.DataFrame(records)

    return rec_df, pd.DataFrame(states)


def run_phase10_paper_desk(*, cfg: Phase10PaperDeskConfig) -> str:
    run_root = os.path.join(cfg.runs_root, cfg.stage3_run_id)
    out_dir = os.path.join(run_root, "stage10_paper_desk")
    os.makedirs(out_dir, exist_ok=True)

    bt = _load_backtest(run_root)
    _validate_inputs(cfg, bt)

    cutoff = max(1, int(len(bt) * float(cfg.replay_fraction)))
    replay_df = bt.iloc[:cutoff].copy()
    forward_df = bt.iloc[cutoff:].copy()

    replay_trades, replay_states = _simulate_book(
        replay_df,
        start_cash=float(cfg.starting_capital),
        max_contracts=int(cfg.max_contracts_per_trade),
        reserve_floor=float(cfg.reserve_cash_floor_usd),
        max_concurrent_positions=int(cfg.max_concurrent_positions),
        settlement_lag_trades=int(cfg.settlement_lag_trades),
        segment="historical_replay",
    )

    start_forward_cash = (
        float(replay_states.iloc[-1]["cash"])
        if not replay_states.empty
        else float(cfg.starting_capital)
    )
    forward_trades, forward_states = _simulate_book(
        forward_df,
        start_cash=start_forward_cash,
        max_contracts=int(cfg.max_contracts_per_trade),
        reserve_floor=float(cfg.reserve_cash_floor_usd),
        max_concurrent_positions=int(cfg.max_concurrent_positions),
        settlement_lag_trades=int(cfg.settlement_lag_trades),
        segment="forward_paper_sim",
    )

    trade_journal = pd.concat([replay_trades, forward_trades], ignore_index=True)
    portfolio_state = pd.concat([replay_states, forward_states], ignore_index=True)

    # required artifacts
    runlog_path = os.path.join(out_dir, "runlog.jsonl")
    with open(runlog_path, "w", encoding="utf-8") as f:
        for row in trade_journal.to_dict(orient="records"):
            f.write(json.dumps(row) + "\n")

    trade_journal.to_csv(os.path.join(out_dir, "trade_journal.csv"), index=False)
    portfolio_state.to_csv(os.path.join(out_dir, "portfolio_state_log.csv"), index=False)

    total_trades = int((trade_journal["status"] == "executed").sum()) if not trade_journal.empty else 0
    total_pnl = float(trade_journal["trade_pnl"].sum()) if not trade_journal.empty else 0.0
    final_cash = (
        float(portfolio_state.iloc[-1]["cash"]) if not portfolio_state.empty else float(cfg.starting_capital)
    )

    gross_cost_total = float(trade_journal["gross_cost"].sum()) if not trade_journal.empty else 0.0
    fees_total = float((trade_journal["qty"] * trade_journal["fee_per_contract"]).sum()) if not trade_journal.empty else 0.0
    settlement_total = float(total_pnl + gross_cost_total)

    pnl_attr = {
        "starting_capital": float(cfg.starting_capital),
        "ending_cash": final_cash,
        "realized_pnl_total": total_pnl,
        "gross_cost_total": gross_cost_total,
        "settlement_total": settlement_total,
        "fees_total": fees_total,
        "executed_trade_count": total_trades,
    }
    with open(os.path.join(out_dir, "pnl_attribution_report.json"), "w", encoding="utf-8") as f:
        json.dump(pnl_attr, f, indent=2)

    # Reconciliation checks
    calc_ending = float(cfg.starting_capital) + float(total_pnl)
    rec = {
        "starting_plus_pnl": round(calc_ending, 6),
        "ending_cash": round(final_cash, 6),
        "difference": round(final_cash - calc_ending, 8),
        "runlog_rows": sum(1 for _ in open(runlog_path, "r", encoding="utf-8")),
        "journal_rows": int(len(trade_journal)),
        "reconciled": abs(final_cash - calc_ending) < 1e-6,
        "silent_failure_detected": False,
    }
    if rec["runlog_rows"] != rec["journal_rows"]:
        rec["silent_failure_detected"] = True
        rec["reconciled"] = False

    with open(os.path.join(out_dir, "reconciliation_report.json"), "w", encoding="utf-8") as f:
        json.dump(rec, f, indent=2)

    # Replay report markdown
    with open(os.path.join(out_dir, "replay_report.md"), "w", encoding="utf-8") as f:
        f.write("# Phase 10 Paper Desk Replay Report\n\n")
        f.write(f"- run_id: {cfg.stage3_run_id}\n")
        f.write(f"- created_at: {_utc_now_iso()}\n")
        f.write(f"- starting_capital_usd: {cfg.starting_capital:.2f}\n")
        f.write(f"- replay_fraction: {cfg.replay_fraction:.2f}\n")
        f.write(f"- executed_trades: {total_trades}\n")
        f.write(f"- realized_pnl_usd: {total_pnl:.4f}\n")
        f.write(f"- ending_cash_usd: {final_cash:.4f}\n")
        f.write(f"- reconciled: {rec['reconciled']}\n")

    # Daily report sample
    with open(os.path.join(out_dir, "daily_report_sample.md"), "w", encoding="utf-8") as f:
        f.write("# Daily Paper Desk Report (Autogenerated Sample)\n\n")
        f.write(f"Date: {_utc_now_iso()}\n\n")
        f.write("## Summary\n")
        f.write(f"- Executed trades: {total_trades}\n")
        f.write(f"- Day PnL: {total_pnl:.4f} USD\n")
        f.write(f"- End cash: {final_cash:.4f} USD\n")
        f.write(f"- Reconciliation: {'PASS' if rec['reconciled'] else 'FAIL'}\n\n")
        f.write("## Notes\n")
        f.write("- Paper mode only; no live orders sent.\n")
        f.write("- Capital envelope hard-limited to starting bankroll, reserve floor, and affordability checks.\n")
        f.write(f"- Guardrails: reserve floor ${cfg.reserve_cash_floor_usd:.2f}, max concurrent positions {cfg.max_concurrent_positions}.\n")

    # Validation dashboard artifacts
    reserve_check = bool((trade_journal["cash_after"] >= (float(cfg.reserve_cash_floor_usd) - 1e-9)).all()) if not trade_journal.empty else True
    concurrency_check = bool((trade_journal.get("open_positions_after", pd.Series(dtype=float)) <= int(cfg.max_concurrent_positions)).all()) if not trade_journal.empty else True

    dashboard = {
        "run_id": cfg.stage3_run_id,
        "created_at": _utc_now_iso(),
        "risk_controls": {
            "starting_capital_usd": float(cfg.starting_capital),
            "reserve_cash_floor_usd": float(cfg.reserve_cash_floor_usd),
            "max_concurrent_positions": int(cfg.max_concurrent_positions),
            "settlement_lag_trades": int(cfg.settlement_lag_trades),
        },
        "metrics": {
            "executed_trade_count": total_trades,
            "realized_pnl": total_pnl,
            "ending_cash": final_cash,
            "max_drawdown_proxy": float((portfolio_state["cash"].cummax() - portfolio_state["cash"]).max())
            if not portfolio_state.empty
            else 0.0,
            "max_open_positions_observed": int(trade_journal["open_positions_after"].max()) if (not trade_journal.empty and "open_positions_after" in trade_journal.columns) else 0,
            "reserve_floor_breaches": int((trade_journal["cash_after"] < float(cfg.reserve_cash_floor_usd)).sum()) if not trade_journal.empty else 0,
        },
        "checks": {
            "cash_nonnegative": bool((portfolio_state["cash"] >= -1e-9).all()) if not portfolio_state.empty else True,
            "reconciliation_pass": bool(rec["reconciled"]),
            "no_silent_failure": not bool(rec["silent_failure_detected"]),
            "reserve_floor_respected": reserve_check,
            "max_concurrency_respected": concurrency_check,
        },
    }
    with open(os.path.join(out_dir, "validation_dashboard.json"), "w", encoding="utf-8") as f:
        json.dump(dashboard, f, indent=2)

    png_path = os.path.join(out_dir, "validation_dashboard.png")
    if plt is not None:
        fig = plt.figure(figsize=(8, 4))
        if not portfolio_state.empty:
            plt.plot(range(len(portfolio_state)), portfolio_state["cash"], label="cash")
        else:
            plt.plot([0], [cfg.starting_capital], label="cash")
        plt.axhline(cfg.starting_capital, linestyle="--", linewidth=1, label="start")
        plt.title("Phase10 Paper Desk — Cash Curve")
        plt.xlabel("Step")
        plt.ylabel("USD")
        plt.legend()
        plt.tight_layout()
        fig.savefig(png_path, dpi=140)
        plt.close(fig)
    else:
        # 1x1 transparent PNG fallback (no optional plotting deps installed).
        raw = base64.b64decode(
            "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO5sK4QAAAAASUVORK5CYII="
        )
        with open(png_path, "wb") as f:
            f.write(raw)

    # Delegation ledger
    ledger = {
        "phase": "phase10",
        "mode": "paper_only",
        "created_at": _utc_now_iso(),
        "config": asdict(cfg),
        "subtasks": [
            {"task": "historical_replay_simulation", "status": "done"},
            {"task": "forward_paper_simulation", "status": "done"},
            {"task": "artifact_emission", "status": "done"},
            {"task": "reconciliation", "status": "done" if rec["reconciled"] else "failed"},
        ],
        "outputs": [
            "replay_report.md",
            "runlog.jsonl",
            "trade_journal.csv",
            "portfolio_state_log.csv",
            "pnl_attribution_report.json",
            "reconciliation_report.json",
            "daily_report_sample.md",
            "validation_dashboard.json",
            "validation_dashboard.png",
            "delegation_ledger.json",
        ],
    }
    with open(os.path.join(out_dir, "delegation_ledger.json"), "w", encoding="utf-8") as f:
        json.dump(ledger, f, indent=2)

    if not rec["reconciled"]:
        raise RuntimeError("Phase10 reconciliation failed; artifacts generated but run not consistent")

    return out_dir
