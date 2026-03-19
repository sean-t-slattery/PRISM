# KALSHI_DEMO_LIFECYCLE_CONTRACT_RECONCILIATION

## Contract source used
Primary machine-readable source: `https://docs.kalshi.com/openapi.yaml`.

## Relevant contract points
- Get Order: `GET /portfolio/orders/{order_id}`
- Get Orders: `GET /portfolio/orders`
- Get Historical Orders: `GET /historical/orders`
- Cancel Order: `DELETE /portfolio/orders/{order_id}`
- Decrease Order: `POST /portfolio/orders/{order_id}/decrease`
- Get Fills: `GET /portfolio/fills`
- User Data Timestamp: `GET /exchange/user_data_timestamp`
  - docs indicate short delay in API reflection and recommend websocket/event stream pairing for best immediacy.

## Key divergence identified
Prior PRISM implementation attempted cancel at:
- `DELETE /portfolio/orders/{order_id}/cancel`

This diverged from official contract and caused 404.

## Reconciliation outcome
- Cancel path corrected to `DELETE /portfolio/orders/{order_id}`.
- Diagnostic call against prior order_id succeeded and returned a canceled order payload with `reduced_by_fp`.

## Timing/visibility note
Read surfaces queried through `query-exchange` remained stale/empty during probe window while write/cancel responses from exchange-facing endpoints returned concrete order state. This supports eventual-consistency/visibility-lag interpretation rather than fake submission.
