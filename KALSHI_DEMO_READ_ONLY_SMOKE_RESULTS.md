# KALSHI_DEMO_READ_ONLY_SMOKE_RESULTS

## Run
- Script: `scripts/kalshi/run_demo_read_only_smoke.py`
- Run ID: `kalshi-demo-readonly-20260319T2000Z`
- Demo root: `https://demo-api.kalshi.co/trade-api/v2`

## Endpoint checks
1. `GET /portfolio/balance` -> PASS
2. `GET /markets` -> PASS
3. `GET /markets/<selected_market>/orderbook` -> PASS

## Sanitized artifact
- `runs/kalshi-demo-readonly-20260319T2000Z/kalshi_demo_read_only/read_only_smoke.json`

## Interpretation
Read-only connectivity is coherent across account-safe and market-data paths in demo mode.
