# KALSHI_DEMO_OPERATOR_RUNBOOK

## Scope
Kalshi DEMO integration operations for PRISM. Not production authorization.

## Current state
- Read-only demo integration: ready.
- UI/API reconciliation: substantially resolved for order-placement event mapping.
- Filled entry + immediate flatten proof: still pending a future bounded rerun.

## Key reconciliation takeaways
1. UI "Order Placed" corroborates that prior PRISM submissions created real venue activity.
2. REST query/list/historical/fills surfaces can lag or behave inconsistently relative to write/cancel acknowledgments.
3. Corrected cancel contract remains `DELETE /portfolio/orders/{order_id}`.
4. For strongest immediate lifecycle evidence in future write validation, include websocket/live-event capture.

## Required environment (local only)
- `KALSHI_ENV=demo`
- `KALSHI_DEMO_API_ROOT=https://demo-api.kalshi.co/trade-api/v2`
- `KALSHI_DEMO_API_KEY_ID=<demo key id>`
- `KALSHI_DEMO_PRIVATE_KEY_PATH=<local untracked pem path>`

## Write gate requirements (any write-capable action)
- `KALSHI_ENV=demo`
- `KALSHI_DEMO_WRITE_ENABLE=1`
- explicit `--execute`
- approval token match
- bounded order constraints

## Boundary
- Demo readiness is not production readiness.
- No unrestricted demo order permission is implied.
