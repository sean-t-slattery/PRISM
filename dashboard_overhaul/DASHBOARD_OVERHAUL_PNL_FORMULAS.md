# DASHBOARD_OVERHAUL_PNL_FORMULAS

## Contract-level payoff
Let:
- side ∈ {YES, NO}
- y ∈ {0,1} be resolved outcome (1 = YES resolves true)
- p_entry ∈ [0,1] be entry price in dollars
- q be quantity (currently q=1)

### Payoff
- If side = YES: payoff = y
- If side = NO: payoff = 1 - y

### Realized PnL at close
\[
\text{realized\_pnl} = q \cdot (\text{payoff} - p_{entry})
\]

## Per-market PnL
\[
\text{market\_pnl}(m) = \sum_{i: market_i=m} \text{realized\_pnl}_i
\]

## Per-strategy PnL
\[
\text{strategy\_pnl}(s) = \sum_{i: strategy_i=s} \text{realized\_pnl}_i
\]

## Cumulative PnL time series
For sorted events t=1..T:
\[
\text{pnl\_point}_t = \text{realized\_pnl}_t + \text{unrealized\_pnl}_t
\]
\[
\text{cumulative\_pnl}_t = \sum_{k=1}^{t} \text{pnl\_point}_k
\]

## Mark price usage (current window)
- Entry proxy uses best quote when available; else posterior-based proxy.
- Full-depth-driven mark-to-market is not yet available for resolved Stage3C markets due depth gap (see orderbook gap report).
