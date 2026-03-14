# DASHBOARD_OVERHAUL_PNL_ALL_STRATEGIES_TEST

## Scope
- Input registry: `dashboard_overhaul/data/strategy_registry.json`
- Input pnl: `dashboard_overhaul/data/pnl_cumulative.json`
- Input trades: `dashboard_overhaul/data/simulated_strategy_trades.csv`

## Results
- Total deployed strategies tested: **150**
- Strategies with canonical PnL rows: **129** (86.00%)
- Strategies with no canonical rows: **21**

## Why some strategies show no data
Current canonical execution logs for this dashboard window attribute trades to a subset of strategies only. Strategies without canonical trade rows are now explicitly classified as `NO_DATA_IN_CURRENT_CANONICAL_WINDOW`.

## Output table
See: `dashboard_overhaul/DASHBOARD_OVERHAUL_PNL_ALL_STRATEGIES_TEST.csv`
