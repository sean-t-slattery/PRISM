# PHASE22 Window Automation Notes (Provisional)

## Purpose
Automate periodic **paper-only** evidence ticks for long-horizon validation windows under:

- `runs/phase22_long_horizon/<window_id>/`

This automation does **not** imply long-horizon acceptance by itself. It only builds retained evidence streams.

## Tick Script
- Script: `scripts/phase22/window_tick.py`
- Recommended cadence (active sessions): every 5 minutes
- Gap warning threshold: 30 minutes (configurable via `--gap-minutes`)

### Per-tick outputs appended
- `heartbeat.jsonl`
- `monitor_events.jsonl`
- `state_snapshots.jsonl`
- `anomaly_events.jsonl` (only when anomalies are detected)
- `tick_receipts/tick-<ts>.json`

## Source Artifacts Used
- Monitor snapshot inputs (fixture-backed):
  - `runs/phase20_reliability/warn_decision.json`
  - `runs/phase20_reliability/alert_decision.json`
  - `runs/phase20_reliability/safe_stop_decision.json`
- State integrity input:
  - `runs/phase19_state/reconciliation_report.json`
- Local window streams:
  - existing `heartbeat.jsonl`, `monitor_events.jsonl`, `state_snapshots.jsonl`
  - optional `trade_journal.csv`, `portfolio_equity_curve.csv`

## Fail-safe Behavior
If any source artifact is missing:
- the tick still completes,
- anomaly record(s) are appended to `anomaly_events.jsonl`,
- receipt status is set to `ok_with_anomalies`.

If heartbeat gap exceeds threshold, a `HEARTBEAT_GAP` anomaly is recorded.

## Aggregate Updates
- Script: `scripts/phase22/aggregate_long_horizon_snapshot.py`
- Regenerates:
  - `PHASE22_LONG_HORIZON_RUN_LOG.csv`
  - `PHASE22_MONITOR_EVENT_SUMMARY.csv`

Aggregation now includes dynamic rows derived from accumulated window logs in `runs/phase22_long_horizon/*`.

## Limits / No-overclaim Guard
- Current monitor snapshots are fixture-backed control-path evidence, not production incident history.
- Window evidence remains **provisional** until true long-horizon acceptance criteria are met (e.g., sustained 28-day continuity with full integrity coverage).
