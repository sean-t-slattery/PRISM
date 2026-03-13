# DASHBOARD_OVERHAUL_TRADE_MARKER_SPEC

## Canonical source
- `dashboard_overhaul/data/simulated_strategy_trades.csv`
- `dashboard_overhaul/data/market_{market_id}_trades.json`

## Required marker fields
- `trade_id`
- `timestamp`
- `market_id`
- `strategy_id`
- `action` (`BUY`/`SELL`)
- `contract_side` (`YES`/`NO`)
- `qty`
- `price`
- `position_effect`
- `realized_pnl`

## Visual rules
- BUY = green marker
- SELL = red marker
- YES label = green-tinted text
- NO label = red-tinted text
- Marker hover/drilldown must show full row semantics in plain language

## Plain-language hover example
`BUY YES 1 @ 0.50 opened position for strategy STRAT_NO_t0.01_u0.2_v0_pc3`
