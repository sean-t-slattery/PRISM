# Dashboard Overhaul API Specification (Workstream 8)

## Base behavior

- Service: FastAPI backend at `deployment/render-backend/app/main.py`
- Data source: local canonical ETL outputs under `dashboard_overhaul/data/`
- External network calls: none
- Response envelope (success):

```json
{ "ok": true, "data": { } }
```

- Response envelope (error):

```json
{
  "ok": false,
  "error": {
    "code": "MISSING_CANONICAL_DATA|INVALID_JSON|INVALID_RANGE|NOT_FOUND",
    "message": "...",
    "details": {}
  }
}
```

## Endpoints

### GET /health
Returns service status and canonical file presence check.

### GET /api/strategy-registry
Returns `strategy_registry.json`.

### GET /api/strategy-summaries
Returns `strategy_summaries.json`.

### GET /api/markets
Returns `markets.json`.

### GET /api/market/{market_id}/playback?range=day|week|full
Returns `market_{market_id}_playback_{range}.json`.

### GET /api/market/{market_id}/orderbook?range=day|week|full
Returns `market_{market_id}_orderbook_{range}.json`.

### GET /api/market/{market_id}/trades
Returns `market_{market_id}_trades.json`.

### GET /api/pnl/cumulative?strategy_id=&market_id=&range=
Reads `pnl_cumulative.json`; applies optional filters:
- `strategy_id`
- `market_id`
- `range` in `day|week|full`

Returns `{ items: [...], count: n }`.

### GET /api/pnl/strategy/{strategy_id}
Reads `pnl_strategy.json` and returns strategy-specific series/object.
If strategy has no canonical rows, returns explicit no-data object (`status=NO_DATA_IN_CURRENT_CANONICAL_WINDOW`).

### GET /api/pnl/strategy-matrix
Reads `strategy_pnl_matrix.json`; returns all deployed strategies with explicit coverage/status fields, including strategies with zero canonical rows.

### GET /api/leakage-boundaries?market_id=
Reads `leakage_boundaries.json`; optional `market_id` filter.
