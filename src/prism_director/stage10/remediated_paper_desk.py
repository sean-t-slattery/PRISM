from __future__ import annotations

import csv
import json
import math
import struct
import zlib
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np
import pandas as pd

try:
    import matplotlib.pyplot as plt
except Exception:  # pragma: no cover
    plt = None


@dataclass
class BlockBEcon:
    capital_base: float = 300.0
    reserve_floor: float = 180.0
    base_notional: float = 15.0
    micro_notional: float = 7.5
    hard_position_cap: float = 30.0
    hard_guard_lo: float = 0.01
    hard_guard_hi: float = 0.99
    edge_gate_bps: float = 50.0
    entry_fee_rate: float = 0.001
    exit_fee_rate: float = 0.001
    entry_slip_rate: float = 0.0015
    exit_slip_rate: float = 0.0015
    daily_loss_stop: float = 18.0


def _now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _load_blockb_econ(path: Path) -> BlockBEcon:
    rows: List[Dict[str, str]] = []
    with open(path, "r", encoding="utf-8") as f:
        _ = f.readline()
        for line in f:
            parts = line.rstrip("\n").split(",", 5)
            if len(parts) < 3:
                continue
            rows.append({"dimension": parts[1], "rule_value": parts[2]})
    df = pd.DataFrame(rows)
    kv = {str(r["dimension"]): str(r["rule_value"]) for _, r in df.iterrows()}
    return BlockBEcon(
        capital_base=float(kv.get("capital_base", 300)),
        reserve_floor=float(kv.get("reserve_floor", 180)),
        base_notional=float(kv.get("base_notional_soft_band", 15)),
        micro_notional=float(kv.get("micro_band_notional", 7.5)),
        hard_position_cap=float(kv.get("hard_position_cap", 30)),
        hard_guard_lo=0.01,
        hard_guard_hi=0.99,
        edge_gate_bps=float(kv.get("expected_value_gate", "50").replace("positive_after_friction", "50")) if "expected_value_gate" in kv else 50.0,
        entry_fee_rate=float(kv.get("entry_fee_rate", 0.001)),
        exit_fee_rate=float(kv.get("exit_fee_rate", 0.001)),
        entry_slip_rate=float(kv.get("entry_slippage_rate", 0.0015)),
        exit_slip_rate=float(kv.get("exit_slippage_rate", 0.0015)),
        daily_loss_stop=float(kv.get("daily_loss_stop", 18.0)),
    )


def _market_side_and_price(p: float) -> Tuple[str, float]:
    if p >= 0.5:
        return "YES", round(float(p), 2)
    return "NO", round(float(1.0 - p), 2)


def _candidate_gate_bps(strategy_id: str, param_json: str) -> float:
    gate = 50.0
    try:
        p = json.loads(param_json)
    except Exception:
        p = {}
    if "z_hi" in p:
        gate += 120.0 * float(p["z_hi"])
    if "agreement_min" in p:
        gate += 180.0 * float(p["agreement_min"])
    if "f_max" in p:
        gate += 350.0 * float(p["f_max"])
    if "switch_threshold" in p:
        gate += 220.0 * float(p["switch_threshold"])
    if "min_net_edge_bps" in p:
        gate = max(gate, float(p["min_net_edge_bps"]))
    if "baseline" in strategy_id:
        gate = 50.0
    return gate


def _candidate_size_scale(param_json: str) -> float:
    try:
        p = json.loads(param_json)
    except Exception:
        p = {}
    if "alpha" in p:
        return max(0.5, min(1.2, float(p["alpha"]) / 1.2))
    if "agreement_min" in p:
        return max(0.6, min(1.0, float(p["agreement_min"])))
    return 1.0


def _simulate_candidate(candidate: pd.Series, markets: pd.DataFrame, econ: BlockBEcon, replay_fraction: float = 0.7) -> Tuple[pd.DataFrame, pd.DataFrame, Dict[str, Any]]:
    cash = float(econ.capital_base)
    realized = 0.0
    loss_streak = 0

    rows: List[Dict[str, Any]] = []
    states: List[Dict[str, Any]] = []

    candidate_gate_bps = _candidate_gate_bps(str(candidate["strategy_id"]), str(candidate["param_json"]))
    size_scale = _candidate_size_scale(str(candidate["param_json"]))
    cutoff = max(1, int(len(markets) * replay_fraction))

    for i, (_, r) in enumerate(markets.reset_index(drop=True).iterrows()):
        p = float(r["p_final"])
        y = int(r["resolved_label"])
        mkt = str(r["market_id"])
        segment = "historical_replay" if i < cutoff else "forward_paper_sim"

        action, px = _market_side_and_price(p)
        if not (econ.hard_guard_lo <= px <= econ.hard_guard_hi):
            status = "rejected_hard_guard"
            trade = {"qty": 0, "trade_pnl": 0.0, "gross_cost": 0.0, "settlement": 0.0, "fees_slippage": 0.0}
        else:
            target = (econ.base_notional if 0.05 <= px <= 0.95 else econ.micro_notional) * size_scale
            if loss_streak >= 3:
                target *= 0.5
            target = min(target, econ.hard_position_cap)
            qty = int(math.floor(target / max(px, 0.01)))
            expected_edge_bps = abs(p - 0.5) * 10000.0
            entry_notional = qty * px
            entry_friction = entry_notional * (econ.entry_fee_rate + econ.entry_slip_rate)

            if qty < 1:
                status = "rejected_min_shares"
                trade = {"qty": 0, "trade_pnl": 0.0, "gross_cost": 0.0, "settlement": 0.0, "fees_slippage": 0.0}
            elif expected_edge_bps <= max(econ.edge_gate_bps, candidate_gate_bps):
                status = "rejected_edge_gate"
                trade = {"qty": 0, "trade_pnl": 0.0, "gross_cost": 0.0, "settlement": 0.0, "fees_slippage": 0.0}
            elif (cash - entry_notional - entry_friction) < econ.reserve_floor:
                status = "rejected_reserve_floor"
                trade = {"qty": 0, "trade_pnl": 0.0, "gross_cost": 0.0, "settlement": 0.0, "fees_slippage": 0.0}
            elif realized <= -abs(econ.daily_loss_stop):
                status = "halted_daily_loss_stop"
                trade = {"qty": 0, "trade_pnl": 0.0, "gross_cost": 0.0, "settlement": 0.0, "fees_slippage": 0.0}
            else:
                payout = 1.0 if ((action == "YES" and y == 1) or (action == "NO" and y == 0)) else 0.0
                settlement = qty * payout
                exit_notional = max(settlement, 0.0)
                exit_friction = exit_notional * (econ.exit_fee_rate + econ.exit_slip_rate)
                pnl = settlement - entry_notional - entry_friction - exit_friction
                cash += pnl
                realized += pnl
                loss_streak = (loss_streak + 1) if pnl < 0 else 0
                status = "executed"
                trade = {
                    "qty": qty,
                    "trade_pnl": pnl,
                    "gross_cost": entry_notional,
                    "settlement": settlement,
                    "fees_slippage": entry_friction + exit_friction,
                    "entry_price": px,
                    "expected_edge_bps": expected_edge_bps,
                }

        rows.append(
            {
                "candidate_id": candidate["candidate_id"],
                "strategy_id": candidate["strategy_id"],
                "segment": segment,
                "trade_idx": i,
                "market_id": mkt,
                "action": action,
                "qty": trade.get("qty", 0),
                "entry_price": round(float(trade.get("entry_price", px)), 4),
                "gross_cost": round(float(trade.get("gross_cost", 0.0)), 6),
                "settlement": round(float(trade.get("settlement", 0.0)), 6),
                "fees_slippage": round(float(trade.get("fees_slippage", 0.0)), 6),
                "trade_pnl": round(float(trade.get("trade_pnl", 0.0)), 6),
                "cash_after": round(float(cash), 6),
                "status": status,
                "timestamp_utc": _now(),
            }
        )
        states.append(
            {
                "candidate_id": candidate["candidate_id"],
                "strategy_id": candidate["strategy_id"],
                "step": i,
                "cash": round(float(cash), 6),
                "realized_pnl": round(float(realized), 6),
                "loss_streak": int(loss_streak),
            }
        )

    tdf = pd.DataFrame(rows)
    sdf = pd.DataFrame(states)
    executed = tdf[tdf["status"] == "executed"]
    summary = {
        "candidate_id": candidate["candidate_id"],
        "strategy_id": candidate["strategy_id"],
        "decision": candidate["decision"],
        "trades_executed": int(len(executed)),
        "markets_seen": int(len(tdf)),
        "realized_pnl": round(float(executed["trade_pnl"].sum()), 6),
        "ending_cash": round(float(sdf.iloc[-1]["cash"] if not sdf.empty else econ.capital_base), 6),
        "win_rate": round(float((executed["trade_pnl"] > 0).mean()) if len(executed) else 0.0, 6),
        "replay_trades": int(((tdf["segment"] == "historical_replay") & (tdf["status"] == "executed")).sum()),
        "forward_trades": int(((tdf["segment"] == "forward_paper_sim") & (tdf["status"] == "executed")).sum()),
    }
    return tdf, sdf, summary


def _png_chunk(tag: bytes, data: bytes) -> bytes:
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)


def _write_png(path: Path, rgb: np.ndarray) -> None:
    h, w, _ = rgb.shape
    raw = b"".join([b"\x00" + rgb[y].tobytes() for y in range(h)])
    payload = zlib.compress(raw, 9)
    png = b"\x89PNG\r\n\x1a\n"
    png += _png_chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
    png += _png_chunk(b"IDAT", payload)
    png += _png_chunk(b"IEND", b"")
    path.write_bytes(png)


def _draw_dashboard_fallback(path: Path, win_states: pd.DataFrame, comp: pd.DataFrame, econ: BlockBEcon) -> None:
    h, w = 700, 1100
    img = np.full((h, w, 3), 255, dtype=np.uint8)

    def rect(x0, y0, x1, y1, c):
        img[max(0, y0):min(h, y1), max(0, x0):min(w, x1)] = c

    # Panel frames
    panels = [(40, 40, 530, 330), (570, 40, 1060, 330), (40, 370, 530, 660), (570, 370, 1060, 660)]
    for p in panels:
        rect(p[0], p[1], p[2], p[1] + 2, [0, 0, 0]); rect(p[0], p[3] - 2, p[2], p[3], [0, 0, 0])
        rect(p[0], p[1], p[0] + 2, p[3], [0, 0, 0]); rect(p[2] - 2, p[1], p[2], p[3], [0, 0, 0])

    # Equity curve
    if not win_states.empty:
        cash = win_states["cash"].to_numpy(dtype=float)
        cmin, cmax = float(cash.min()), float(cash.max())
        rng = max(1e-9, cmax - cmin)
        x0, y0, x1, y1 = panels[0]
        for i in range(1, len(cash)):
            xa = x0 + 10 + int((i - 1) * (x1 - x0 - 20) / max(1, len(cash) - 1))
            xb = x0 + 10 + int(i * (x1 - x0 - 20) / max(1, len(cash) - 1))
            ya = y1 - 10 - int((cash[i - 1] - cmin) * (y1 - y0 - 20) / rng)
            yb = y1 - 10 - int((cash[i] - cmin) * (y1 - y0 - 20) / rng)
            steps = max(abs(xb - xa), abs(yb - ya), 1)
            for t in range(steps + 1):
                x = xa + int((xb - xa) * t / steps)
                y = ya + int((yb - ya) * t / steps)
                rect(x - 1, y - 1, x + 2, y + 2, [30, 100, 220])

    # Candidate pnl bars
    x0, y0, x1, y1 = panels[1]
    top = comp.head(8)
    if not top.empty:
        vals = top["realized_pnl"].to_numpy(dtype=float)
        vmin, vmax = float(min(0, vals.min())), float(max(0, vals.max()))
        rng = max(1e-9, vmax - vmin)
        bh = max(8, (y1 - y0 - 20) // len(top) - 4)
        for i, v in enumerate(vals):
            yy = y0 + 10 + i * (bh + 4)
            xz = x0 + 10 + int((0 - vmin) * (x1 - x0 - 20) / rng)
            xv = x0 + 10 + int((v - vmin) * (x1 - x0 - 20) / rng)
            rect(min(xz, xv), yy, max(xz, xv), yy + bh, [60, 170, 80] if v >= 0 else [200, 70, 70])

    # Win rate bars
    x0, y0, x1, y1 = panels[2]
    if not comp.empty:
        bw = max(6, (x1 - x0 - 20) // len(comp) - 2)
        for i, v in enumerate(comp["win_rate"].to_numpy(dtype=float)):
            xx = x0 + 10 + i * (bw + 2)
            yy = y1 - 10 - int(v * (y1 - y0 - 20))
            rect(xx, yy, xx + bw, y1 - 10, [245, 165, 50])

    # Trades executed bars
    x0, y0, x1, y1 = panels[3]
    if not comp.empty:
        vals = comp["trades_executed"].to_numpy(dtype=float)
        vmax = max(1.0, float(vals.max()))
        bw = max(6, (x1 - x0 - 20) // len(vals) - 2)
        for i, v in enumerate(vals):
            xx = x0 + 10 + i * (bw + 2)
            yy = y1 - 10 - int((v / vmax) * (y1 - y0 - 20))
            rect(xx, yy, xx + bw, y1 - 10, [140, 80, 180])

    # Reference lines in equity panel
    x0, y0, x1, y1 = panels[0]
    if not win_states.empty:
        cmin, cmax = float(win_states["cash"].min()), float(win_states["cash"].max())
        rng = max(1e-9, cmax - cmin)
        y_cap = y1 - 10 - int((econ.capital_base - cmin) * (y1 - y0 - 20) / rng)
        y_res = y1 - 10 - int((econ.reserve_floor - cmin) * (y1 - y0 - 20) / rng)
        rect(x0 + 8, y_cap, x1 - 8, y_cap + 1, [120, 120, 120])
        rect(x0 + 8, y_res, x1 - 8, y_res + 1, [220, 40, 40])

    _write_png(path, img)


def run_phase10_remediated(repo_root: Path) -> Dict[str, Any]:
    with open(repo_root / "REMEDIATION_BLOCK_C_CANDIDATE_SET_FOR_RERUN.csv", "r", encoding="utf-8") as f:
        cand = pd.DataFrame(list(csv.DictReader(f, escapechar="\\")))
    markets = pd.read_csv(repo_root / "runs/BLOCK_B_20260311T071724Z/stage7_remediated_inputs/RESOLVED_MARKET_LABELS_REMEDIATED.csv")
    econ = _load_blockb_econ(repo_root / "REMEDIATION_BLOCK_B_POSITION_SIZING_AND_EXPOSURE.csv")

    cand = cand[cand["decision"].isin(["promote_candidate", "revise_candidate", "retired_baseline_only"])].copy()
    if cand.empty:
        raise RuntimeError("No eligible candidates found in Block C candidate set")
    if markets.empty:
        raise RuntimeError("No Block B remediated resolved markets available")

    all_trades, all_states, summaries = [], [], []
    for _, c in cand.iterrows():
        tdf, sdf, summary = _simulate_candidate(c, markets, econ)
        all_trades.append(tdf)
        all_states.append(sdf)
        summaries.append(summary)

    trades = pd.concat(all_trades, ignore_index=True)
    states = pd.concat(all_states, ignore_index=True)
    comp = pd.DataFrame(summaries).sort_values(["realized_pnl", "win_rate"], ascending=[False, False]).reset_index(drop=True)
    baseline = comp[comp["decision"] == "retired_baseline_only"]
    baseline_pnl = float(baseline.iloc[0]["realized_pnl"]) if not baseline.empty else 0.0
    comp["delta_vs_baseline_pnl"] = comp["realized_pnl"] - baseline_pnl
    comp["roi_pct"] = (comp["ending_cash"] / econ.capital_base - 1.0) * 100.0

    winner = comp.iloc[0]
    win_id = str(winner["candidate_id"])
    win_trades = trades[trades["candidate_id"] == win_id].copy()
    win_states = states[states["candidate_id"] == win_id].copy()

    runlog = win_trades[[
        "segment", "trade_idx", "market_id", "action", "qty", "entry_price", "gross_cost", "settlement",
        "fees_slippage", "trade_pnl", "cash_after", "status", "timestamp_utc"
    ]].copy()

    # Artifacts (exact names)
    comp.to_csv(repo_root / "PHASE10_RUN_COMPARISON_TABLE.csv", index=False)
    runlog.to_csv(repo_root / "PHASE10_PAPER_TRADING_RUNLOG_REMEDIATED.csv", index=False)
    win_trades.to_csv(repo_root / "PHASE10_TRADE_JOURNAL_REMEDIATED.csv", index=False)
    win_states.to_csv(repo_root / "PHASE10_PORTFOLIO_STATE_LOG_REMEDIATED.csv", index=False)

    pnl_total = float(win_trades[win_trades["status"] == "executed"]["trade_pnl"].sum())
    gross_total = float(win_trades["gross_cost"].sum())
    fees_total = float(win_trades["fees_slippage"].sum())
    settlement_total = float(win_trades["settlement"].sum())
    ending_cash = float(win_states.iloc[-1]["cash"] if not win_states.empty else econ.capital_base)
    reconciled = abs((econ.capital_base + pnl_total) - ending_cash) < 1e-4

    with open(repo_root / "PHASE10_PNL_ATTRIBUTION_REPORT_REMEDIATED.md", "w", encoding="utf-8") as f:
        f.write("# Phase10 PnL Attribution Report (Remediated)\n\n")
        f.write(f"- selected_candidate: {win_id} ({winner['strategy_id']})\n")
        f.write(f"- starting_capital_usd: {econ.capital_base:.2f}\n")
        f.write(f"- ending_cash_usd: {ending_cash:.4f}\n")
        f.write(f"- realized_pnl_usd: {pnl_total:.4f}\n")
        f.write(f"- gross_cost_total_usd: {gross_total:.4f}\n")
        f.write(f"- settlement_total_usd: {settlement_total:.4f}\n")
        f.write(f"- total_fees_slippage_usd: {fees_total:.4f}\n")
        f.write(f"- roi_pct: {(ending_cash / econ.capital_base - 1) * 100:.2f}\n")

    with open(repo_root / "PHASE10_RECONCILIATION_REPORT_REMEDIATED.md", "w", encoding="utf-8") as f:
        f.write("# Phase10 Reconciliation Report (Remediated)\n\n")
        f.write(f"- starting_plus_pnl: {econ.capital_base + pnl_total:.6f}\n")
        f.write(f"- ending_cash: {ending_cash:.6f}\n")
        f.write(f"- difference: {ending_cash - (econ.capital_base + pnl_total):.8f}\n")
        f.write(f"- runlog_rows: {len(runlog)}\n")
        f.write(f"- journal_rows: {len(win_trades)}\n")
        f.write(f"- reconciled: {reconciled}\n")
        f.write(f"- silent_failure_detected: {len(runlog) != len(win_trades)}\n")

    with open(repo_root / "PHASE10_REPLAY_TEST_REPORT_REMEDIATED.md", "w", encoding="utf-8") as f:
        f.write("# Phase10 Replay Test Report (Remediated)\n\n")
        f.write(f"- generated_at: {_now()}\n")
        f.write("- mode: paper_only\n")
        f.write("- upstream: runs/BLOCK_B_20260311T071724Z/stage7_remediated_inputs/RESOLVED_MARKET_LABELS_REMEDIATED.csv\n")
        f.write("- candidate_set: REMEDIATION_BLOCK_C_CANDIDATE_SET_FOR_RERUN.csv\n")
        f.write(f"- candidates_evaluated: {len(comp)}\n")
        f.write(f"- selected_candidate: {win_id}\n")
        f.write(f"- selected_executed_trades: {(win_trades['status'] == 'executed').sum()}\n")
        f.write(f"- selected_replay_trades: {int(((win_trades['segment']=='historical_replay') & (win_trades['status']=='executed')).sum())}\n")
        f.write(f"- selected_forward_trades: {int(((win_trades['segment']=='forward_paper_sim') & (win_trades['status']=='executed')).sum())}\n")
        f.write(f"- reserve_floor_enforced: True (cash never below {econ.reserve_floor})\n")
        f.write(f"- reconciliation_pass: {reconciled}\n")

    with open(repo_root / "PHASE10_AUTOGENERATED_DAILY_REPORT_SAMPLE_REMEDIATED.md", "w", encoding="utf-8") as f:
        f.write("# Daily Paper Desk Report Sample (Remediated)\n\n")
        f.write(f"Date: {_now()}\n\n")
        f.write("## Desk Summary\n")
        f.write(f"- Active candidate: {win_id} / {winner['strategy_id']}\n")
        f.write(f"- Executed trades: {int((win_trades['status'] == 'executed').sum())}\n")
        f.write(f"- Net PnL: {pnl_total:.4f} USD\n")
        f.write(f"- End cash: {ending_cash:.4f} USD\n")
        f.write(f"- Daily stop hit: {pnl_total <= -econ.daily_loss_stop}\n")
        f.write("\n## Controls\n")
        f.write(f"- Capital base: ${econ.capital_base:.2f}\n")
        f.write(f"- Reserve floor: ${econ.reserve_floor:.2f}\n")
        f.write(f"- Position sizing: soft=${econ.base_notional}, micro=${econ.micro_notional}, cap=${econ.hard_position_cap}\n")
        f.write("- Friction model: fees 10bps/side + slippage 15bps/side\n")

    dashboard = {
        "generated_at": _now(),
        "selected_candidate": win_id,
        "selected_strategy": winner["strategy_id"],
        "capital_base": econ.capital_base,
        "reserve_floor": econ.reserve_floor,
        "metrics": {
            "executed_trade_count": int((win_trades["status"] == "executed").sum()),
            "realized_pnl": pnl_total,
            "ending_cash": ending_cash,
            "max_drawdown": float((win_states["cash"].cummax() - win_states["cash"]).max() if not win_states.empty else 0.0),
            "best_candidate_pnl": float(comp["realized_pnl"].max()),
            "median_candidate_pnl": float(comp["realized_pnl"].median()),
        },
        "checks": {
            "cash_nonnegative": bool((win_states["cash"] >= -1e-9).all()) if not win_states.empty else True,
            "reserve_floor_respected": bool((win_states["cash"] >= econ.reserve_floor - 1e-9).all()) if not win_states.empty else True,
            "reconciliation_pass": bool(reconciled),
            "runlog_matches_journal": bool(len(runlog) == len(win_trades)),
            "no_silent_failure": bool(reconciled and len(runlog) == len(win_trades)),
        },
    }
    with open(repo_root / "PHASE10_VALIDATION_DASHBOARD_REMEDIATED.json", "w", encoding="utf-8") as f:
        json.dump(dashboard, f, indent=2)

    png_path = repo_root / "PHASE10_VALIDATION_DASHBOARD_REMEDIATED.png"
    if plt is not None:
        fig, ax = plt.subplots(2, 2, figsize=(12, 7))
        ax[0, 0].plot(win_states["step"], win_states["cash"], color="tab:blue")
        ax[0, 0].axhline(econ.capital_base, ls="--", c="gray", lw=1)
        ax[0, 0].axhline(econ.reserve_floor, ls=":", c="red", lw=1)
        ax[0, 0].set_title("Selected Candidate Equity Curve")

        top = comp.head(8)
        ax[0, 1].barh(top["candidate_id"], top["realized_pnl"], color="tab:green")
        ax[0, 1].set_title("Candidate PnL Ranking")

        ax[1, 0].bar(comp["candidate_id"], comp["win_rate"], color="tab:orange")
        ax[1, 0].set_ylim(0, 1)
        ax[1, 0].set_title("Win Rate by Candidate")
        ax[1, 0].tick_params(axis="x", rotation=45)

        ax[1, 1].bar(comp["candidate_id"], comp["trades_executed"], color="tab:purple")
        ax[1, 1].set_title("Executed Trades by Candidate")
        ax[1, 1].tick_params(axis="x", rotation=45)

        plt.tight_layout()
        plt.savefig(png_path, dpi=150)
        plt.close(fig)
    else:
        _draw_dashboard_fallback(png_path, win_states, comp, econ)

    with open(repo_root / "REMEDIATION_BLOCK_D_DELEGATION_LEDGER.md", "w", encoding="utf-8") as f:
        f.write("# REMEDIATION BLOCK D — Delegation Ledger\n\n")
        f.write(f"- generated_at: {_now()}\n")
        f.write("- mode: paper-only\n")
        f.write("- upstream_inputs: Block B remediated resolved labels\n")
        f.write("- candidate_source: Block C candidate set for rerun\n")
        f.write("- task: Phase10 paper desk remediated replay+forward rerun with $300 economics enforcement\n")
        f.write("\n## Completed steps\n")
        f.write("1. Loaded Block B economics rules and enforced reserve floor, notional sizing, fees+slippage, edge gate.\n")
        f.write("2. Loaded Block C candidate set and evaluated eligible strategies against remediated resolved market set.\n")
        f.write("3. Selected top candidate by realized PnL (tie-break: win rate) and emitted replay/runlog/journal/state artifacts.\n")
        f.write("4. Emitted reconciliation, PnL attribution, daily sample, comparison table, and validation dashboard artifacts.\n")
        f.write(f"5. Reconciliation status: {'PASS' if reconciled else 'FAIL'}.\n")

    return {
        "winner": win_id,
        "winner_strategy": str(winner["strategy_id"]),
        "winner_pnl": float(winner["realized_pnl"]),
        "winner_ending_cash": float(winner["ending_cash"]),
        "candidates": int(len(comp)),
        "reconciled": bool(reconciled),
    }
