# Stage 7 — Posterior-signal trading research (backtest only)

- stage3_run_id: STAGE3C_20260306T054554Z
- created_at: 2026-03-06T05:51:32.109634Z

## Hypotheses

H1: Posterior mean direction (p_final) contains predictive signal correlated with eventual resolution.
H2: Thresholding away near-0.5 markets improves signal-to-noise.

## Backtest design

- Unit sizing: 1 contract per trade
- Entry price: best quotes if available; else p_final-derived fallback
- Fee: 0.01 per contract
- Slippage penalty: 0.01

## Results (strategy comparison table)

strategy,n_trades,pnl_sum,pnl_mean,hit_rate,used_quotes_any
threshold_dir_0.02,0,0.0,,,False
threshold_dir_0.05,0,0.0,,,False
threshold_dir_0.10,0,0.0,,,False
threshold_dir_0.15,0,0.0,,,False


## Best observed strategy (by pnl_sum)

{
  "strategy": "threshold_dir_0.02",
  "n_trades": 0,
  "pnl_sum": 0.0,
  "pnl_mean": NaN,
  "hit_rate": NaN,
  "used_quotes_any": false
}