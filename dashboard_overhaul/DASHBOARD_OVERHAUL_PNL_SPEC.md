# DASHBOARD_OVERHAUL_PNL_SPEC

## Canonical scope (current implementation window)
- Data source: `dashboard_overhaul/data/simulated_strategy_trades.csv`
- Market universe: finalized markets from `runs/STAGE3C_20260306T054554Z/stage6/RESOLVED_MARKET_LABELS.csv`
- Strategy scope: operable whitelist subset from `Phase 6/02 Deployable Registry/DEPLOYABLE_STRATEGY_REGISTRY_V1.csv`
- Boundary: paper-only (no live trade execution)

## PnL objects
1. **Per-trade realized PnL**
   - Computed on `SELL/CLOSE` trade rows in `simulated_strategy_trades.csv`.
2. **Per-market PnL**
   - Sum of realized PnL for trade rows sharing `market_id`.
3. **Per-strategy PnL**
   - Sum of realized PnL for trade rows sharing `strategy_id`.
4. **Cumulative PnL**
   - Time-ordered cumulative sum of `realized_pnl + unrealized_pnl` in `pnl_timeseries.csv`.

## Current semantics
- Entry event: synthetic `BUY` at entry price.
- Exit event: synthetic `SELL` at resolution payout (1 for correct side, else 0).
- Realized PnL appears on exit event.
- Unrealized PnL is currently zeroed in canonical output (explicitly marked and auditable).

## API mapping
- `/api/pnl/cumulative` -> `pnl_cumulative.json`
- `/api/pnl/strategy/{strategy_id}` -> `pnl_strategy.json`
- `/api/market/{market_id}/trades` -> `market_{market_id}_trades.json`

## Traceability guarantee
Each PnL point is traceable via:
- `timestamp`
- `trade_id`
- `market_id`
- `strategy_id`
- `price`
- `realized_pnl`
