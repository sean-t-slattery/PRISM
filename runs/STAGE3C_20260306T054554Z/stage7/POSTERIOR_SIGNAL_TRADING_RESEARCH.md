# Stage 7 — Posterior-signal trading research (simulation-only)

- stage3_run_id: STAGE3C_20260306T054554Z
- created_at: 2026-03-06T05:49:14.874101Z

## Scope and hard constraints

- No live trading. No order placement. Research/backtest only.
- Uses only resolved labels and PRISM posterior outputs.

## Strategy tested

Directional threshold strategy with threshold=0.05:
- Buy YES if p_final >= 0.5+thr
- Buy NO  if p_final <= 0.5-thr
- Otherwise HOLD

### Execution model (explicit assumption)

This backtest assumes entry price equals the model-implied probability (YES: p_final; NO: 1-p_final), minus a per-contract fee. This is not a microstructure fill model; it is a self-consistent proxy
 used to test whether posterior direction correlates with realized outcomes.

## Results

strategy,n_trades,pnl_sum,pnl_mean,hit_rate,fee_per_contract
threshold_dir_0.05,0,0.0,0.0,,0.01
