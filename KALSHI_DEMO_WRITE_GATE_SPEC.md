# KALSHI_DEMO_WRITE_GATE_SPEC

## Purpose
Prevent accidental venue-side writes during demo integration.

## Gate implementation
- Script: `scripts/kalshi/run_demo_write_smoke_gated.py`

## Required conditions (all must pass)
1. `KALSHI_ENV=demo`
2. `KALSHI_DEMO_WRITE_ENABLE=1`
3. `--execute` flag present
4. `--approval-token` matches `KALSHI_DEMO_WRITE_APPROVAL_TOKEN`

## Default state
- OFF by default (`KALSHI_DEMO_WRITE_ENABLE=0`).

## Recheck evidence
- `runs/kalshi-demo-writegate-20260319T2053Z/kalshi_demo_write_gate/write_gate_result.json`
- `runs/kalshi-demo-writegate-20260319T2127Z/kalshi_demo_write_gate/write_gate_result.json`
- Result: `executed=false` (prepared-not-executed) when gate not explicitly enabled

## Lifecycle contract note
- Cancellation semantics are bound to `DELETE /portfolio/orders/{order_id}` (not `/cancel`).
- Any cleanup action must still pass the same explicit gating conditions.
