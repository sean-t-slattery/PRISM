# DASHBOARD_OVERHAUL_PNL_ALL_STRATEGIES_TEST

## Scope
- Input registry: `dashboard_overhaul/data/strategy_registry.json`
- Input pnl matrix: `dashboard_overhaul/data/strategy_pnl_matrix.json`
- Input trades: `dashboard_overhaul/data/simulated_strategy_trades.csv`
- Input playback tape: `dashboard_overhaul/data/market_playback_points.csv`

## Coverage checks
- Total deployed strategies tested: **150**
- Strategies with canonical PnL rows: **150** (100.00%)
- Strategies with no canonical rows: **0**
- Per-strategy coverage counts: **{'HAS_DATA': 150}**

## Portfolio-level performance (close trades)
- Total close trades: **477**
- Win count: **321**
- Loss count: **21**
- Win rate: **67.2956%**
- Net realized PnL (USD): **310.550496**
- ROI on $300 base: **103.516832%**
- ROI denominator assumption: **fixed $300 capital base**

## Trade quality checks
- Winning close trades present: **True** (count=321)
- Losing close trades present: **True** (count=21)
- Distinct win-rate values across covered strategies: **3**
- Win-rate distribution not all identical: **True**

## Capital base checks
- Expected capital base: **300.0**
- Matrix capital base uniform at 300: **True** (values=[300.0])
- JSON-level capital base present and correct: **True**

## Market playback checks
- Markets in playback tape: **8**
- Total playback points: **27678**

## Output table
See: `dashboard_overhaul/DASHBOARD_OVERHAUL_PNL_ALL_STRATEGIES_TEST.csv`
