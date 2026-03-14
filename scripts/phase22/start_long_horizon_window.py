from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def append_jsonl(path: Path, record: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, sort_keys=True) + "\n")


def ensure_csv(path: Path, header: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        path.write_text(header + "\n", encoding="utf-8")


def main() -> None:
    p = argparse.ArgumentParser(description="Initialize Phase22 long-horizon paper validation window (paper-only).")
    p.add_argument("--repo-root", default=str(Path(__file__).resolve().parents[2]))
    p.add_argument("--window-id", default="")
    args = p.parse_args()

    repo_root = Path(args.repo_root).resolve()
    window_id = args.window_id.strip() or f"phase22-window-{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}"
    run_dir = repo_root / "runs" / "phase22_long_horizon" / window_id
    run_dir.mkdir(parents=True, exist_ok=True)

    marker = {
        "ts_utc": utc_now(),
        "event": "WINDOW_START",
        "window_id": window_id,
        "paper_only": True,
        "live_trading_actions": "none",
    }

    append_jsonl(run_dir / "heartbeat.jsonl", {**marker, "stream": "heartbeat", "status": "initialized"})
    append_jsonl(run_dir / "monitor_events.jsonl", {**marker, "stream": "monitor_events", "severity": "INIT"})
    append_jsonl(run_dir / "state_snapshots.jsonl", {**marker, "stream": "state_snapshots", "state": "initialized"})
    append_jsonl(run_dir / "restart_events.jsonl", {**marker, "stream": "restart_events", "status": "none"})

    ensure_csv(run_dir / "portfolio_equity_curve.csv", "ts_utc,equity_usd,realized_pnl,unrealized_pnl")
    ensure_csv(run_dir / "trade_journal.csv", "ts_utc,trade_id,strategy_id,market_id,side,price,size,status")

    summary = {
        "window_id": window_id,
        "initialized_at": marker["ts_utc"],
        "run_dir": str(run_dir),
        "paper_only": True,
        "note": "Initialization only. Long-horizon acceptance requires sustained multi-day evidence.",
    }

    (run_dir / "window_init_summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
