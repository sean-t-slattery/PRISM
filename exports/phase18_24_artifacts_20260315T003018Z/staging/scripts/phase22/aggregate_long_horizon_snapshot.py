from __future__ import annotations

import csv
import json
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any


@dataclass
class RunSnapshot:
    run_id: str
    stage: str
    started_at_utc: str
    ended_at_utc: str
    duration_hours: str
    source_path: str
    mode: str
    executed_trades: str
    realized_pnl_usd: str
    ending_cash_usd: str
    max_drawdown_abs_usd: str
    reserve_floor_breaches: str
    monitor_severity: str
    state_integrity_status: str
    notes: str


def _load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _load_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    out: list[dict[str, Any]] = []
    for ln in path.read_text(encoding="utf-8").splitlines():
        ln = ln.strip()
        if not ln:
            continue
        try:
            out.append(json.loads(ln))
        except json.JSONDecodeError:
            out.append({"raw": ln, "parse_error": True})
    return out


def _read_csv_rows(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def _parse_ts(ts: str) -> datetime | None:
    if not ts:
        return None
    try:
        return datetime.fromisoformat(ts.replace("Z", "+00:00"))
    except ValueError:
        return None


def _duration_hours(started_at_utc: str, ended_at_utc: str) -> str:
    s = _parse_ts(started_at_utc)
    e = _parse_ts(ended_at_utc)
    if not s or not e:
        return ""
    return f"{(e - s).total_seconds() / 3600.0:.2f}"


def _last_timestamp_from_trade_csv(path: Path) -> str:
    rows = _read_csv_rows(path)
    if not rows:
        return ""
    return rows[-1].get("timestamp_utc", "") or rows[-1].get("ts_utc", "")


def build_run_log(repo_root: Path) -> list[RunSnapshot]:
    rows: list[RunSnapshot] = []

    # Legacy fixed evidence (retained for continuity).
    stage10 = repo_root / "runs/STAGE3C_20260306T054554Z/stage10_paper_desk"
    if (stage10 / "validation_dashboard.json").exists() and (stage10 / "pnl_attribution_report.json").exists():
        dash = _load_json(stage10 / "validation_dashboard.json")
        pnl = _load_json(stage10 / "pnl_attribution_report.json")
        started = "2026-03-11T15:06:01.262987Z"
        ended = _last_timestamp_from_trade_csv(stage10 / "trade_journal.csv")
        rows.append(
            RunSnapshot(
                run_id=dash.get("run_id", "STAGE3C_20260306T054554Z"),
                stage="stage10_paper_desk",
                started_at_utc=started,
                ended_at_utc=ended,
                duration_hours=_duration_hours(started, ended),
                source_path="runs/STAGE3C_20260306T054554Z/stage10_paper_desk",
                mode="historical_replay+forward_paper_sim",
                executed_trades=str(pnl.get("executed_trade_count", "")),
                realized_pnl_usd=str(pnl.get("realized_pnl_total", "")),
                ending_cash_usd=str(pnl.get("ending_cash", "")),
                max_drawdown_abs_usd=str(dash.get("metrics", {}).get("max_drawdown_proxy", "")),
                reserve_floor_breaches=str(dash.get("metrics", {}).get("reserve_floor_breaches", "")),
                monitor_severity="N/A",
                state_integrity_status="N/A",
                notes="Short-run evidence only; not long-horizon.",
            )
        )

    p19_src = repo_root / "runs/phase19_state/reconciliation_report.json"
    if p19_src.exists():
        p19 = _load_json(p19_src)
        rows.append(
            RunSnapshot(
                run_id="phase19-demo-run",
                stage="phase19_state",
                started_at_utc="2026-03-14T19:18:41Z",
                ended_at_utc=str(p19.get("checked_at", "")),
                duration_hours="0.00",
                source_path="runs/phase19_state/reconciliation_report.json",
                mode="state_fixture",
                executed_trades="1",
                realized_pnl_usd="0.0",
                ending_cash_usd="995.8",
                max_drawdown_abs_usd="N/A",
                reserve_floor_breaches="N/A",
                monitor_severity="N/A",
                state_integrity_status=str(p19.get("status", "")),
                notes="State reconciliation fixture evidence.",
            )
        )

    # Dynamic window-level long-horizon snapshots.
    base = repo_root / "runs" / "phase22_long_horizon"
    if base.exists():
        for win in sorted([p for p in base.iterdir() if p.is_dir()]):
            hb = _load_jsonl(win / "heartbeat.jsonl")
            mon = _load_jsonl(win / "monitor_events.jsonl")
            st = _load_jsonl(win / "state_snapshots.jsonl")
            an = _load_jsonl(win / "anomaly_events.jsonl")
            trades = _read_csv_rows(win / "trade_journal.csv")

            started = hb[0].get("ts_utc", "") if hb else ""
            ended = hb[-1].get("ts_utc", "") if hb else ""
            latest_mon = mon[-1] if mon else {}
            latest_state = st[-1] if st else {}
            peak_severity = latest_mon.get("global_severity", latest_mon.get("severity", "N/A"))
            integrity = latest_state.get("state_integrity_status", latest_state.get("state", "N/A"))

            rows.append(
                RunSnapshot(
                    run_id=win.name,
                    stage="phase22_long_horizon_window",
                    started_at_utc=started,
                    ended_at_utc=ended,
                    duration_hours=_duration_hours(started, ended),
                    source_path=str(win.relative_to(repo_root)),
                    mode="paper_only_window_ticks",
                    executed_trades=str(len(trades)),
                    realized_pnl_usd="N/A",
                    ending_cash_usd="N/A",
                    max_drawdown_abs_usd="N/A",
                    reserve_floor_breaches="N/A",
                    monitor_severity=str(peak_severity),
                    state_integrity_status=str(integrity),
                    notes=(
                        f"tick_count={len(hb)}; anomalies={len(an)}; provisional evidence only "
                        "until full long-horizon window criteria are met."
                    ),
                )
            )

    return rows


def write_run_log(rows: list[RunSnapshot], out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(
            [
                "run_id",
                "stage",
                "started_at_utc",
                "ended_at_utc",
                "duration_hours",
                "source_path",
                "mode",
                "executed_trades",
                "realized_pnl_usd",
                "ending_cash_usd",
                "max_drawdown_abs_usd",
                "reserve_floor_breaches",
                "monitor_severity",
                "state_integrity_status",
                "notes",
            ]
        )
        for r in rows:
            w.writerow(
                [
                    r.run_id,
                    r.stage,
                    r.started_at_utc,
                    r.ended_at_utc,
                    r.duration_hours,
                    r.source_path,
                    r.mode,
                    r.executed_trades,
                    r.realized_pnl_usd,
                    r.ending_cash_usd,
                    r.max_drawdown_abs_usd,
                    r.reserve_floor_breaches,
                    r.monitor_severity,
                    r.state_integrity_status,
                    r.notes,
                ]
            )


def write_monitor_summary(repo_root: Path, out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(
            [
                "event_ts_utc",
                "scenario",
                "global_severity",
                "global_action",
                "degraded_mode",
                "allow_strategy_output",
                "manual_reset_required",
                "reason_count",
                "source_path",
                "classification",
            ]
        )

        # Static phase20 fixture snapshots.
        p20 = repo_root / "runs/phase20_reliability"
        for scenario, fn in [
            ("warn", "warn_decision.json"),
            ("alert", "alert_decision.json"),
            ("safe_stop", "safe_stop_decision.json"),
        ]:
            src = p20 / fn
            if not src.exists():
                continue
            d = _load_json(src)
            w.writerow(
                [
                    "2026-03-14T19:20:18Z",
                    scenario,
                    d.get("global_severity", ""),
                    d.get("global_action", ""),
                    d.get("degraded_mode", ""),
                    d.get("allow_strategy_output", ""),
                    d.get("manual_reset_required", ""),
                    len(d.get("reasons", [])),
                    f"runs/phase20_reliability/{fn}",
                    "policy_fixture",
                ]
            )

        # Dynamic window monitor tick snapshots.
        base = repo_root / "runs" / "phase22_long_horizon"
        if base.exists():
            for win in sorted([p for p in base.iterdir() if p.is_dir()]):
                for rec in _load_jsonl(win / "monitor_events.jsonl"):
                    if rec.get("event") == "WINDOW_START":
                        continue
                    snapshots = rec.get("snapshots", [])
                    for snap in snapshots:
                        w.writerow(
                            [
                                rec.get("ts_utc", ""),
                                f"{win.name}:{snap.get('scenario', '')}",
                                snap.get("global_severity", rec.get("global_severity", "")),
                                snap.get("global_action", ""),
                                "",
                                "",
                                "",
                                snap.get("reason_count", ""),
                                snap.get("source_path", str((win / "monitor_events.jsonl").relative_to(repo_root))),
                                "window_tick_snapshot",
                            ]
                        )


def main() -> None:
    repo_root = Path(__file__).resolve().parents[2]
    run_log_out = repo_root / "PHASE22_LONG_HORIZON_RUN_LOG.csv"
    monitor_out = repo_root / "PHASE22_MONITOR_EVENT_SUMMARY.csv"

    rows = build_run_log(repo_root)
    write_run_log(rows, run_log_out)
    write_monitor_summary(repo_root, monitor_out)

    print(f"wrote {run_log_out}")
    print(f"wrote {monitor_out}")


if __name__ == "__main__":
    main()
