# KALSHI_DEMO_WRITE_GATE_SPEC

## Purpose
Prevent any accidental venue-side write behavior during demo integration.

## Gate design
Script: `scripts/kalshi/run_demo_write_smoke_gated.py`

A write-capable path is blocked unless ALL are true:
1. `KALSHI_ENV=demo`
2. `KALSHI_DEMO_WRITE_ENABLE=1`
3. `--execute` flag provided
4. `--approval-token` matches `KALSHI_DEMO_WRITE_APPROVAL_TOKEN`

## Default state
- OFF by default (`KALSHI_DEMO_WRITE_ENABLE=0`).
- In this pass, even if all controls pass, script remains prepared-not-executed by explicit safeguard.
