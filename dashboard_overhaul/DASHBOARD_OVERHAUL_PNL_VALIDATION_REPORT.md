# DASHBOARD_OVERHAUL_PNL_VALIDATION_REPORT

## Validation run
- Runner: `python3 scripts/dashboard_overhaul/build_canonical_dashboard_data.py`
- Data snapshot: `dashboard_overhaul/data/*`

## Consistency checks
1. Sum of realized trade PnL equals final cumulative PnL
   - Sum(realized_pnl from `simulated_strategy_trades.csv`) = **2.5**
   - Final(`cumulative_pnl` from `pnl_timeseries.csv`) = **2.5**
   - Result: **PASS**

2. Event coverage
   - Trade events: 14 rows
   - PnL timeseries events: 14 rows
   - Result: **PASS**

3. Scope coverage
   - Markets covered: 7 resolved markets
   - Strategies covered: 1 operable strategy (current canonical simulation pass)
   - Result: **PARTIAL** (strategy breadth expansion in progress)

## Exceptions
- Full-depth orderbook linkage for these 7 resolved markets is missing; depth coverage is `BEST_ONLY`.
- Mark-to-market remains constrained by available quote data.

## Conclusion
PnL arithmetic is internally consistent for the current canonical simulation layer, with explicit depth-coverage limitations documented separately.
