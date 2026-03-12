# Phase 17 Live PnL Simulation Spec

## Purpose
Provide simulated near-real-time paper PnL for desk review.

## Inputs
- `results/<campaign>/<experiment>/summary.json`
- `posterior_points[]` with `p_hat`

## Simulation
For each posterior point i:
- `step_pnl_i = (p_hat_i - 0.5) * 2`
- `cum_pnl_i = cum_pnl_{i-1} + step_pnl_i`

## Additional splits
- historical half = first half cumulative step sum
- forward half = second half cumulative step sum
- realized proxy = historical half
- unrealized proxy = forward half

## Output endpoint
- `/api/pnl`

## Caveat
Paper-only simulation proxy for observability and trend review; not a live execution PnL feed.
