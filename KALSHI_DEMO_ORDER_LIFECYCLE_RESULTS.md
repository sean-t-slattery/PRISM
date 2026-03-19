# KALSHI_DEMO_ORDER_LIFECYCLE_RESULTS

## Observations after submission
From `write_validation.json`:
- submission acknowledged with order object (`status: resting` in immediate response)
- direct order lookup by returned order id -> 404 not_found
- orders snapshot for ticker -> empty list
- fills snapshot by order id -> empty list

## Interpretation
Lifecycle surfaces were not fully coherent post-submission in this run window.
Acknowledge path worked, but follow-up state retrieval did not resolve to a stable observable order/fill state.

## Consequence
Insufficient evidence to claim fully validated gated write lifecycle.
