# PHASE22 Historical Heartbeat Emulation Spec

## Objective
Define a desk-cycle-aware, resolved-market historical emulation with strict 5-minute heartbeat semantics.

## Canonical semantics
- Tick size: 5 minutes
- Horizon ticks: 8064
- Equivalent horizon: 28.0 days
- Tick outputs per interval:
  - `heartbeat.jsonl`
  - `monitor_events.jsonl`
  - `state_snapshots.jsonl`
- Restart stream:
  - `restart_events.jsonl` with RESTART_INIT and RESTART_RESUME_OK
- Anomaly stream:
  - `anomaly_events.jsonl` (if non-empty)

## Desk-cycle states
- PREOPEN, ACTIVE_DESK, RECONCILIATION, IDLE
- State transitions are timestamp-derived and deterministic in emulation.

## Dashboard freshness semantics
- Per-tick freshness metric in seconds.
- Fresh if <= 300s; stale if > 300s.
- Stale observations are recorded as explicit anomalies.

## Evidence location
- Run directory: `runs/phase22_long_horizon_emulation/phase22-emulation-20260316T0118Z`

## Claim boundaries
This spec supports emulation-equivalent validation only and does not imply wall-clock 24/7 runtime or operational SLO attainment.
