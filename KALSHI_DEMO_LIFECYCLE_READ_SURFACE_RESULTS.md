# KALSHI_DEMO_LIFECYCLE_READ_SURFACE_RESULTS

## Probe run
- `runs/kalshi-demo-lifecycle-readprobe-20260319T2100Z/kalshi_demo_lifecycle_readprobe/readprobe.json`

## Surfaces polled (6 intervals)
- `GET /exchange/user_data_timestamp`
- `GET /portfolio/orders/{order_id}`
- `GET /portfolio/orders?status=resting`
- `GET /portfolio/orders?status=canceled`
- `GET /historical/orders`
- `GET /portfolio/fills?order_id=...`

## Findings
- `user_data_timestamp.as_of_time` remained ~2.5h behind current wall-clock and advanced slowly.
- direct get-order remained 404 (`service: query-exchange`) across probe window.
- orders/historical/fills remained empty for the investigated order in the probe window.

## Interpretation
Read-surface ambiguity is strongly consistent with lagged query visibility and service-surface separation, not necessarily absence of a real write event.
