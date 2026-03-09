# Stage 7 — Properties and limitations

## What we can prove (mechanically)

- No-trade safety: this workflow does not place orders; it uses artifacts only.
- Bounded per-contract PnL given entry in [0,1] and payout in {0,1}.

## What we cannot prove from this dataset

- We cannot prove true tradable profitability without a realistic execution model (spread, slippage, fills, latency).
- Observed-window profitability (if any) may not generalize; sample size is small.
