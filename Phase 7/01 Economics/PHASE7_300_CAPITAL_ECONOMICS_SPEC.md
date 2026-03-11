# PHASE7_300_CAPITAL_ECONOMICS_SPEC

## Objective
Rebase simulation/deployment economics from Phase 6 large-capital assumptions to a constrained **$300 capital base** while preserving whitelist-only deployment controls.

## Core Rebased Assumptions
- Capital base: **$300** (fixed, no compounding)
- Tradable price domain: **0.01 to 0.99**
- Fee model: **10 bps per side** (20 bps round-trip)
- Slippage model: **15 bps per side** (30 bps round-trip)
- Total trading friction: **50 bps round-trip**
- Market scope for placement: sports_nba_player_points, sports_nba_spread, sports_nba_total_points, sports_nba_player_assists

## Unit and Notional Definition
Define one share contract as paying $1 on resolution. For entry price p:
- Cost/share = p
- Gross upside/share if win = 1 - p
- Gross downside/share if loss = p

Sizing unit:
- **Base order notional target = $15 per position** (5% of capital)
- Shares ≈ floor(15 / p)
- Hard cap notional per position = **$30** (10% of capital)

## Concurrency Constraints
- Max concurrent open positions: **4**
- Target deployed capital at max concurrency: 4 x $15 = **$60** (20% utilization)
- Absolute deployed capital ceiling (including add-ons): **$120** (40% utilization)
- Remainder reserved for adverse move handling, slippage variance, and order retries.

## Friction-Adjusted PnL
For notional N entered and exited once:
- Fees = 0.002 x N
- Slippage = 0.003 x N
- Net friction = 0.005 x N

Net PnL = Gross PnL - (0.005 x N)
ROI = Net PnL / 300

## Practical Price-Band Controls
To prevent pathological share counts and poor fill behavior:
- Soft-trade band: **0.05 to 0.95**
- Hard-guard band: execution allowed only within **0.01 to 0.99**
- At p < 0.05 or p > 0.95, orders require reduced size (50% of base notional) and single-order mode.

## Deployment Posture
Status under $300 base: **fragile but operable** under restricted-go controls, whitelist-only placement, and strict concurrency caps.