# KALSHI_DEMO_IDENTIFIER_AND_PATH_AUDIT

## Code paths audited
- `src/prism_kalshi_live/connectors/kalshi_rest.py`
- `scripts/kalshi/run_demo_write_validation.py`

## Identifier mapping findings
- Submission response contains:
  - `order.order_id`
  - `order.client_order_id`
- Prior ambiguity was not due to wrong identifier extraction for cancel: the same `order_id` succeeded with corrected cancel endpoint.

## Path findings
- Lookup path was already aligned: `GET /portfolio/orders/{order_id}`
- Cancel path was incorrect and is now corrected:
  - from `/portfolio/orders/{order_id}/cancel`
  - to `/portfolio/orders/{order_id}` (DELETE)
- Added connector support for:
  - `decrease_order` (`POST /portfolio/orders/{order_id}/decrease`)
  - `get_historical_orders`

## Instrumentation improvements
`run_demo_write_validation.py` now captures:
- pre/post `user_data_timestamp`
- orders snapshot
- historical orders snapshot
- fills snapshot
- sanitized submission payload and response
