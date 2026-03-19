# KALSHI_DEMO_OPERATOR_RUNBOOK

## Scope
Kalshi DEMO integration operations for PRISM. Not production authorization.

## Required environment (local only)
- `KALSHI_ENV=demo`
- `KALSHI_DEMO_API_ROOT=https://demo-api.kalshi.co/trade-api/v2`
- `KALSHI_DEMO_API_KEY_ID=<demo key id>`
- `KALSHI_DEMO_PRIVATE_KEY_PATH=<local untracked pem path>`

## Secret handling
- Keep key material only in local untracked paths (e.g., `.secrets/`).
- Restrict permissions (`chmod 600`).
- Never commit raw key material.

## Verification sequence
1. Auth verification:
```bash
python3 scripts/kalshi/run_demo_auth_verification.py --run-id <RUN_ID>
```
2. Read-only smoke:
```bash
python3 scripts/kalshi/run_demo_read_only_smoke.py --run-id <RUN_ID>
```
3. Optional write-gate check (no write execution):
```bash
python3 scripts/kalshi/run_demo_write_smoke_gated.py --run-id <RUN_ID>
```

## Expected successful state for read-only readiness
- `/portfolio/balance` authenticated request returns 200
- `/markets` read-only lookup succeeds
- `/markets/<market>/orderbook` lookup succeeds
- write gate remains OFF by default

## Boundary
- Demo readiness is not production readiness.
- Write-capable path remains explicitly gated and off by default.
