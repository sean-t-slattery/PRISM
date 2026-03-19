# KALSHI_DEMO_UI_API_SURFACE_RECONCILIATION

## Official contract basis
Checked against `https://docs.kalshi.com/openapi.yaml` and API-reference pages.

Relevant surfaces:
- write/ack: `POST /portfolio/orders`
- point lookup: `GET /portfolio/orders/{order_id}`
- current orders lists: `GET /portfolio/orders`
- historical orders list: `GET /historical/orders`
- fills: `GET /portfolio/fills`
- positions: `GET /portfolio/positions`
- timing marker: `GET /exchange/user_data_timestamp`
- cleanup: `DELETE /portfolio/orders/{order_id}` and `POST /portfolio/orders/{order_id}/decrease`

## Reconciled interpretation
- UI "Order Placed" is an activity event and does not itself prove fill or open order state.
- API query surfaces can lag (observed via `user_data_timestamp`), so immediate post-submit GET/list may not reflect recent writes.
- A known order_id can be actionable on one surface (e.g., cancel path) while still appearing stale/inconsistent on query/list surfaces.

## What changed from prior assumptions
- The blocker is no longer "did PRISM place real orders?" (UI + API ack + id-level actions confirm yes).
- The blocker is lifecycle-surface coherence and timing consistency across venue/UI/query/PRISM artifacts.
