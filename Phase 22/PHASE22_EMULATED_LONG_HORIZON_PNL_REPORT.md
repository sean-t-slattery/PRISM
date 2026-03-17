# PHASE22 Emulated Long-Horizon PnL Report

## Scope
This report is for constraint-aware historical emulation and does not represent wall-clock live or continuous paper trading runtime.

## Current run
- Run ID: `phase22-emulation-20260316T0118Z`
- Equivalent horizon: 28.0 days at 5-minute ticks
- Mode: historical resolved-market emulation

## PnL stance
- No new execution trades were synthesized for this acceptance emulation window.
- PnL is intentionally not over-claimed from emulation heartbeat continuity alone.
- Emulation pass criteria focus on operational continuity semantics (heartbeat/monitor/state/restart/freshness/anomalies).

## Conservative conclusion
Operational emulation criteria are evidencable from retained logs, but this artifact should not be interpreted as profitability evidence.
