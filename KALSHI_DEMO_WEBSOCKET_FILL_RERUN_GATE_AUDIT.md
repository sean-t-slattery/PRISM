# KALSHI_DEMO_WEBSOCKET_FILL_RERUN_GATE_AUDIT

## Gate controls verified
- `KALSHI_ENV=demo`
- `KALSHI_DEMO_WRITE_ENABLE=1`
- explicit `--execute`
- approval token match
- bounded notional/price/count constraints

## Corrected contracts in use
- `POST /portfolio/orders`
- `GET /portfolio/orders/{order_id}`
- `GET /portfolio/orders`
- `GET /historical/orders`
- `GET /portfolio/fills`
- `GET /portfolio/positions`
- `DELETE /portfolio/orders/{order_id}`
- `POST /portfolio/orders/{order_id}/decrease`
