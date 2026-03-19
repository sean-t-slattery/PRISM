# KALSHI_DEMO_CORRECTED_RERUN_GATE_AUDIT

## Audited paths
- `scripts/kalshi/run_demo_corrected_trade_cycle.py`
- `scripts/kalshi/run_demo_write_gate_negative_tests.py`
- `scripts/kalshi/run_demo_write_smoke_gated.py`

## Gate conditions enforced in corrected trade-cycle harness
1. `KALSHI_ENV=demo`
2. `KALSHI_DEMO_WRITE_ENABLE=1`
3. explicit `--execute`
4. approval token match (`--approval-token` == `KALSHI_DEMO_WRITE_APPROVAL_TOKEN`)
5. bounded order constraints:
   - one market
   - one cycle
   - buy notional <= $10.00 (<=1000 cents)
   - target approx $10 (±$1 tolerance in guard)
   - bounded price 1..99
   - bounded count >=1

## Corrected lifecycle contract checks
- create: `POST /portfolio/orders`
- get order: `GET /portfolio/orders/{order_id}`
- get orders: `GET /portfolio/orders`
- historical orders: `GET /historical/orders`
- fills: `GET /portfolio/fills`
- cancel: `DELETE /portfolio/orders/{order_id}`
- decrease: `POST /portfolio/orders/{order_id}/decrease`
