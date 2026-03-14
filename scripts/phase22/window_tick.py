from __future__ import annotations

import argparse
import csv
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def parse_ts(ts: str) -> datetime | None:
    if not ts:
        return None
    try:
        return datetime.fromisoformat(ts.replace("Z", "+00:00"))
    except ValueError:
        return None


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    rows: list[dict[str, Any]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError:
            rows.append({"parse_error": True, "raw": line})
    return rows


def append_jsonl(path: Path, record: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, sort_keys=True) + "\n")


def count_csv_rows(path: Path) -> int:
    if not path.exists():
        return 0
    with path.open("r", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    return len(rows)


def severity_rank(sev: str) -> int:
    order = {"INFO": 0, "WARN": 1, "ALERT": 2, "SAFE_STOP": 3}
    return order.get(str(sev).upper(), 0)


def main() -> None:
    p = argparse.ArgumentParser(description="Append one Phase22 long-horizon window tick.")
    p.add_argument("--repo-root", default=str(Path(__file__).resolve().parents[2]))
    p.add_argument("--window-id", required=True)
    p.add_argument("--gap-minutes", type=int, default=30)
    args = p.parse_args()

    repo_root = Path(args.repo_root).resolve()
    tick_ts = utc_now()
    window_dir = repo_root / "runs" / "phase22_long_horizon" / args.window_id
    window_dir.mkdir(parents=True, exist_ok=True)

    anomalies: list[dict[str, Any]] = []

    # Heartbeat + gap detection
    heartbeat_path = window_dir / "heartbeat.jsonl"
    prior_heartbeats = read_jsonl(heartbeat_path)
    prior_ts = parse_ts(prior_heartbeats[-1].get("ts_utc", "")) if prior_heartbeats else None
    now_dt = parse_ts(tick_ts)
    gap_minutes = None
    gap_flag = False
    if prior_ts and now_dt:
        gap_minutes = (now_dt - prior_ts).total_seconds() / 60.0
        gap_flag = gap_minutes > float(args.gap_minutes)
        if gap_flag:
            anomalies.append(
                {
                    "ts_utc": tick_ts,
                    "window_id": args.window_id,
                    "type": "HEARTBEAT_GAP",
                    "severity": "WARN",
                    "threshold_minutes": args.gap_minutes,
                    "observed_gap_minutes": round(gap_minutes, 2),
                    "notes": "Gap exceeds expected active-session cadence.",
                }
            )

    append_jsonl(
        heartbeat_path,
        {
            "ts_utc": tick_ts,
            "event": "WINDOW_TICK",
            "window_id": args.window_id,
            "stream": "heartbeat",
            "status": "ok",
            "gap_minutes_since_last": None if gap_minutes is None else round(gap_minutes, 2),
            "gap_exceeds_threshold": gap_flag,
            "paper_only": True,
            "live_trading_actions": "none",
        },
    )

    # Monitor summary snapshot (source: phase20 fixture decisions)
    monitor_sources = [
        ("warn", repo_root / "runs" / "phase20_reliability" / "warn_decision.json"),
        ("alert", repo_root / "runs" / "phase20_reliability" / "alert_decision.json"),
        ("safe_stop", repo_root / "runs" / "phase20_reliability" / "safe_stop_decision.json"),
    ]
    monitor_snapshots: list[dict[str, Any]] = []
    for scenario, src in monitor_sources:
        if src.exists():
            d = load_json(src)
            monitor_snapshots.append(
                {
                    "scenario": scenario,
                    "source_path": str(src.relative_to(repo_root)),
                    "global_severity": d.get("global_severity", ""),
                    "global_action": d.get("global_action", ""),
                    "reason_count": len(d.get("reasons", [])),
                }
            )
        else:
            anomalies.append(
                {
                    "ts_utc": tick_ts,
                    "window_id": args.window_id,
                    "type": "MISSING_MONITOR_SOURCE",
                    "severity": "MEDIUM",
                    "source_expected": str(src.relative_to(repo_root)),
                    "notes": "Monitor summary source missing; snapshot kept partial.",
                }
            )

    peak_severity = "INFO"
    if monitor_snapshots:
        peak_severity = max(monitor_snapshots, key=lambda x: severity_rank(x.get("global_severity", "INFO"))).get(
            "global_severity", "INFO"
        )

    append_jsonl(
        window_dir / "monitor_events.jsonl",
        {
            "ts_utc": tick_ts,
            "event": "WINDOW_TICK",
            "window_id": args.window_id,
            "stream": "monitor_events",
            "global_severity": peak_severity,
            "snapshot_count": len(monitor_snapshots),
            "snapshots": monitor_snapshots,
            "classification": "fixture_backed_monitor_snapshot",
            "paper_only": True,
        },
    )

    # State snapshot (source: phase19 reconciliation + local stream health)
    state_src = repo_root / "runs" / "phase19_state" / "reconciliation_report.json"
    state_status = "UNKNOWN"
    state_checked_at = ""
    if state_src.exists():
        state = load_json(state_src)
        state_status = str(state.get("status", "UNKNOWN"))
        state_checked_at = str(state.get("checked_at", ""))
    else:
        anomalies.append(
            {
                "ts_utc": tick_ts,
                "window_id": args.window_id,
                "type": "MISSING_STATE_SOURCE",
                "severity": "MEDIUM",
                "source_expected": str(state_src.relative_to(repo_root)),
                "notes": "State integrity source missing; state snapshot downgraded.",
            }
        )

    append_jsonl(
        window_dir / "state_snapshots.jsonl",
        {
            "ts_utc": tick_ts,
            "event": "WINDOW_TICK",
            "window_id": args.window_id,
            "stream": "state_snapshots",
            "state_integrity_status": state_status,
            "state_source_checked_at": state_checked_at,
            "heartbeat_count": len(prior_heartbeats) + 1,
            "monitor_event_count": len(read_jsonl(window_dir / "monitor_events.jsonl")),
            "trade_rows": count_csv_rows(window_dir / "trade_journal.csv"),
            "equity_rows": count_csv_rows(window_dir / "portfolio_equity_curve.csv"),
            "paper_only": True,
        },
    )

    anomaly_path = window_dir / "anomaly_events.jsonl"
    for rec in anomalies:
        append_jsonl(anomaly_path, rec)

    tick_receipt = {
        "tick_ts_utc": tick_ts,
        "window_id": args.window_id,
        "window_path": str(window_dir),
        "anomaly_count": len(anomalies),
        "anomaly_path": str(anomaly_path.relative_to(repo_root)) if anomaly_path.exists() else "",
        "heartbeat_path": str((window_dir / "heartbeat.jsonl").relative_to(repo_root)),
        "monitor_path": str((window_dir / "monitor_events.jsonl").relative_to(repo_root)),
        "state_path": str((window_dir / "state_snapshots.jsonl").relative_to(repo_root)),
        "status": "ok_with_anomalies" if anomalies else "ok",
        "provisional_only": True,
    }

    receipts_dir = window_dir / "tick_receipts"
    receipts_dir.mkdir(parents=True, exist_ok=True)
    receipt_path = receipts_dir / f"tick-{tick_ts.replace(':', '').replace('-', '')}.json"
    receipt_path.write_text(json.dumps(tick_receipt, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    print(json.dumps(tick_receipt, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
