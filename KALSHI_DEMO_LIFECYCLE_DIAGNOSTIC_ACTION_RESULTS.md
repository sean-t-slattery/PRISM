# KALSHI_DEMO_LIFECYCLE_DIAGNOSTIC_ACTION_RESULTS

## Minimal diagnostic actions taken
Using previously returned order_id (no new order placed):
1. `DELETE /portfolio/orders/{order_id}`
2. `POST /portfolio/orders/{order_id}/decrease` with `reduce_by=1`

Artifact:
- `runs/kalshi-demo-lifecycle-diagnostic-20260319T2100Z/kalshi_demo_lifecycle_diagnostic/diagnostic_action.json`

## Results
- Cancel (DELETE official path): **success**
  - returned order payload with:
    - same order_id
    - `status: canceled`
    - `remaining_count_fp: 0.00`
    - `reduced_by_fp: 1.00`
- Decrease (POST /decrease): 404 not_found after cancellation

## Conclusion
- Lifecycle ambiguity was materially reduced: order_id was real and actionable.
- Prior cancel failure was endpoint mismatch, not fake submission.
- Decrease path appears valid by contract; post-cancel decrease on same order may be invalid/non-applicable.
