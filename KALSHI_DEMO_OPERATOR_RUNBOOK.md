# KALSHI_DEMO_OPERATOR_RUNBOOK

## Scope
Kalshi DEMO integration operations for PRISM. Not production authorization.

## Current lifecycle-investigation status
- Read-only demo integration: ready.
- Lifecycle ambiguity root cause investigated and partially resolved (endpoint contract + lag behavior understood).
- Gated write-path readiness upgrade remains pending a clean lifecycle rerun under corrected paths.

## Required environment (local only)
- `KALSHI_ENV=demo`
- `KALSHI_DEMO_API_ROOT=https://demo-api.kalshi.co/trade-api/v2`
- `KALSHI_DEMO_API_KEY_ID=<demo key id>`
- `KALSHI_DEMO_PRIVATE_KEY_PATH=<local untracked pem path>`

## Key endpoint contracts (official)
- Get order: `GET /portfolio/orders/{order_id}`
- Get orders: `GET /portfolio/orders`
- Historical orders: `GET /historical/orders`
- Cancel order: `DELETE /portfolio/orders/{order_id}`
- Decrease order: `POST /portfolio/orders/{order_id}/decrease`
- Fills: `GET /portfolio/fills`
- User data freshness indicator: `GET /exchange/user_data_timestamp`

## Recommended lifecycle investigation sequence
1. Verify auth
2. Probe read surfaces + `user_data_timestamp`
3. If needed, run one minimal diagnostic action (cancel/decrease on known order)
4. Reassess lifecycle coherence before any readiness upgrade

## Write-gate reminder
Any write-capable action requires all:
- `KALSHI_ENV=demo`
- `KALSHI_DEMO_WRITE_ENABLE=1`
- explicit `--execute`
- approval token match
- bounded order constraints

## Boundary
- Demo readiness is not production readiness.
- No unrestricted demo order permission is implied.
