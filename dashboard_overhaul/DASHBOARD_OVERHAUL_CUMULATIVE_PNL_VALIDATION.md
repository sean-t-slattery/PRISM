# DASHBOARD_OVERHAUL_CUMULATIVE_PNL_VALIDATION

## Checks
- Final cumulative PnL equals total realized trade PnL: PASS
- All cumulative rows include `market_id`: PASS
- All cumulative rows include `strategy_id`: PASS
- Market count in cumulative series equals market count in trade series: PASS (7)

## Current caveat
Only one operable strategy currently materialized in the canonical simulation output for this dashboard slice.
