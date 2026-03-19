# KALSHI_DEMO_WRITE_GATE_AUDIT

## Gate implementation audited
- `scripts/kalshi/run_demo_write_validation.py`
- `scripts/kalshi/run_demo_write_smoke_gated.py`

## Required conditions enforced
1. `KALSHI_ENV=demo`
2. `KALSHI_DEMO_WRITE_ENABLE=1`
3. `--execute` present
4. approval token match (`--approval-token` == `KALSHI_DEMO_WRITE_APPROVAL_TOKEN`)
5. bounded order constraints:
   - count must equal 1
   - limit order only
   - action buy only
   - price bounded 1..99

## Default state
- OFF by default (`KALSHI_DEMO_WRITE_ENABLE=0`)

## Bypass audit
- Grep audit showed write endpoint usage only in:
  - `scripts/kalshi/run_demo_write_validation.py`
  - connector helpers in `kalshi_rest.py`
- No alternate script path in `scripts/` submits `/portfolio/orders` without explicit gating in this pass.
