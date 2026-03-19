# KALSHI_DEMO_UI_API_DIAGNOSTIC_ACTION_RESULTS

## Why diagnostic action was necessary
Read-only probes alone still left ambiguity between stale visibility and invalid order IDs. One minimal action on an existing known order ID was used to isolate this.

## Action run
- artifact: `runs/kalshi-demo-ui-api-diagnostic-20260319T2220Z/kalshi_demo_ui_api_diagnostic/diagnostic.json`

## Actions taken
1. `GET /portfolio/orders/{order_id}` on existing resting order id
2. `DELETE /portfolio/orders/{order_id}`
3. `GET /portfolio/orders/{order_id}` again
4. `GET /portfolio/orders?status=canceled`
5. `GET /historical/orders`

## Results
- pre-cancel get-order: `status=resting`
- cancel: success with `status=canceled`
- immediate post-cancel get-order still showed `status=resting` (inconsistent surface)
- canceled list did not include target order
- historical list remained empty

## Conclusion
This confirms lifecycle-surface inconsistency/lag can persist even after successful actionable state change, reinforcing that UI activity + write ack + id-level actions are more reliable than a single query surface in isolation.
