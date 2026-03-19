# KALSHI_DEMO_READ_ONLY_SMOKE_RESULTS

## Run
- Script: `scripts/kalshi/run_demo_read_only_smoke.py`
- Run ID: `kalshi-demo-readonly-20260319T1930Z`
- Base root: `https://demo-api.kalshi.co/trade-api/v2`

## Endpoint checks
1. `GET /portfolio/balance` -> FAIL (401 Unauthorized)
2. `GET /markets?status=open&limit=20` -> PASS
3. `GET /markets/<selected_market>/orderbook` -> PASS

## Sanitized artifact
- `runs/kalshi-demo-readonly-20260319T1930Z/kalshi_demo_read_only/read_only_smoke.json`

## Interpretation
- Public/read-only market retrieval paths are functioning against demo root.
- Authenticated account-safe connectivity is not solid due `/portfolio/balance` 401.
- Hard-stop condition triggered for claiming full demo integration readiness.
