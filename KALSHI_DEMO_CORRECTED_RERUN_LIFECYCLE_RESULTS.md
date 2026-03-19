# KALSHI_DEMO_CORRECTED_RERUN_LIFECYCLE_RESULTS

## Surfaces observed
- `GET /exchange/user_data_timestamp`
- `GET /portfolio/orders/{buy_order_id}`
- `GET /portfolio/orders` (resting/canceled/executed filters)
- `GET /historical/orders`
- `GET /portfolio/fills`
- `GET /portfolio/positions`

## Observation window
- 8 polls at 2-second intervals.

## Findings
- buy submission acknowledged, but buy order remained non-visible on query surfaces (`get_order` 404 from query-exchange)
- orders/historical/fills/positions remained empty for this cycle
- user_data_timestamp advanced slowly and lagged wall-clock

## Interpretation
Lifecycle visibility lag/surface separation persists. In this cycle no fill/position was formed, so flatten lifecycle could not be exercised.
