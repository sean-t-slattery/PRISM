# KALSHI_DEMO_OPERATOR_RUNBOOK

## Scope
Kalshi DEMO integration operations for PRISM. Not production authorization.

## Current status after corrected bounded rerun
- Read-only demo integration: ready.
- Corrected bounded write rerun executed with one real bounded buy submission.
- Buy did not fill; therefore immediate sell-to-flatten was not executed.
- Write-path readiness remains not yet upgraded.

## Required environment (local only)
- `KALSHI_ENV=demo`
- `KALSHI_DEMO_API_ROOT=https://demo-api.kalshi.co/trade-api/v2`
- `KALSHI_DEMO_API_KEY_ID=<demo key id>`
- `KALSHI_DEMO_PRIVATE_KEY_PATH=<local untracked pem path>`

## Write gate requirements
Any write-capable action requires all:
- `KALSHI_ENV=demo`
- `KALSHI_DEMO_WRITE_ENABLE=1`
- explicit `--execute`
- approval token match
- bounded order constraints

## Corrected lifecycle contracts
- Create order: `POST /portfolio/orders`
- Get order: `GET /portfolio/orders/{order_id}`
- Get orders: `GET /portfolio/orders`
- Historical orders: `GET /historical/orders`
- Fills: `GET /portfolio/fills`
- Cancel order: `DELETE /portfolio/orders/{order_id}`
- Decrease order: `POST /portfolio/orders/{order_id}/decrease`

## Corrected rerun command (single cycle)
```bash
python3 scripts/kalshi/run_demo_corrected_trade_cycle.py \
  --run-id <RUN_ID> --ticker <TICKER> --side no \
  --buy-count 10 --buy-price 99 --sell-price 1 \
  --execute --approval-token <TOKEN>
```

## Boundary
- Demo readiness is not production readiness.
- No unrestricted demo order permission is implied.
