# DASHBOARD_OVERHAUL_PNL_CODE_AUDIT

## Canonical implementation files
- `scripts/dashboard_overhaul/build_canonical_dashboard_data.py`
- `dashboard_overhaul/data/simulated_strategy_trades.csv`
- `dashboard_overhaul/data/pnl_timeseries.csv`
- `deployment/render-backend/app/data_access.py`
- `deployment/render-backend/app/main.py`

## Calculation path audit
1. ETL builds synthetic entry/exit trade records per resolved market.
2. ETL computes realized PnL on exit rows.
3. ETL writes `pnl_timeseries.csv` with cumulative sum.
4. ETL exports JSON payloads consumed by backend endpoints.
5. Backend exposes filtered cumulative and per-strategy views without recalculating arithmetic.

## Controls and checks
- Missing canonical files produce `MISSING_CANONICAL_DATA` API errors.
- Invalid range filters produce `INVALID_RANGE`.
- Strategy lookup misses produce `NOT_FOUND`.

## Known limitations (explicit)
- Stage3C resolved markets currently lack matching full-depth orderbook snapshots.
- Mark-to-market remains limited to proxy entry references (best quote/posterior).
- Trade logs are simulated from canonical resolution labels, not live fills.
