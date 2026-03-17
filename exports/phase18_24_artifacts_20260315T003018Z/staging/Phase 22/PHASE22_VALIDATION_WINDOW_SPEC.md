# PHASE22 Validation Window Spec (Provisional)

## Status
- **Classification:** PROVISIONAL
- **Reason:** No continuous multi-week paper-trading artifact set is present in `runs/` for a single long-horizon strategy session.
- **Scope:** Define conservative acceptance windows and a bootstrap plan while reporting only currently available evidence.

## Target Validation Window (for paper-only)
1. **Window length:** 28 consecutive calendar days minimum.
2. **Sampling cadence:** At least one heartbeat/monitor snapshot every 5 minutes while system is active.
3. **Run continuity:** No unexplained gaps > 30 minutes during declared active sessions.
4. **State integrity:** 100% reconciliation pass for daily close snapshots; restart replay must preserve idempotency.
5. **Risk guardrails:**
   - Reserve floor breaches = 0
   - Max concurrent positions within configured cap
   - Safe-stop logic blocks strategy output when triggered
6. **PnL evidence quality:**
   - Daily PnL/equity ledger captured
   - Drawdown series captured from realized + mark-to-market equity
   - Attribution source file retained

## Current Evidence Snapshot (available now)
- Stage10 short paper-desk run (seconds-scale, 7 trades): `runs/STAGE3C_20260306T054554Z/stage10_paper_desk/*`
- Phase19 state/reconciliation fixture: `runs/phase19_state/*`
- Phase20 monitor severity fixture (WARN/ALERT/SAFE_STOP): `runs/phase20_reliability/*`
- Phase21 lifecycle transitions fixture: `runs/phase21_lifecycle/fixture-demo/*`

These are useful for **control-path validation** but do **not** satisfy long-horizon duration criteria.

## Bootstrap Plan (to reach non-provisional Phase22)
1. Start a paper-only long-horizon run with fixed run_id and append-only logs.
   - Active bootstrap window initialized: `runs/phase22_long_horizon/phase22-window-20260314T2210Z/`
2. Persist every event stream under `runs/phase22_long_horizon/<run_id>/`:
   - `heartbeat.jsonl`
   - `monitor_events.jsonl`
   - `state_snapshots.jsonl`
   - `restart_events.jsonl`
   - `portfolio_equity_curve.csv`
   - `trade_journal.csv`
3. Execute at least one controlled restart drill per week and verify ledger/state replay integrity.
4. Produce daily rollups and 7-day/28-day aggregates.
5. Re-run Phase22 reports from raw logs; promote from PROVISIONAL only after full-window evidence exists.

## Conservative Acceptance Gate
Phase22 is acceptable for paper claim publication only when:
- 28-day window complete,
- no unresolved integrity anomalies,
- monitor coverage complete,
- and all reported conclusions are backed by retained artifacts.
