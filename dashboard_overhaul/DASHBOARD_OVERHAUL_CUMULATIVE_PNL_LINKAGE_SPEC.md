# DASHBOARD_OVERHAUL_CUMULATIVE_PNL_LINKAGE_SPEC

## Canonical source chain
`simulated_strategy_trades.csv` -> `pnl_timeseries.csv` -> `pnl_cumulative.json` / `pnl_strategy.json`

## Linkage rules
1. Every cumulative point must carry `timestamp`, `market_id`, and `strategy_id`.
2. Market playback drill-up maps each trade row to the nearest cumulative timestamp.
3. Strategy drilldown filters cumulative rows by `strategy_id`.
4. Market drilldown filters cumulative rows by `market_id`.

## Current frontend behavior
- Cumulative chart click resolves nearest point and reports market, strategy, realized pnl, cumulative pnl.
- Market playback is selected independently but uses the same canonical market ids.
