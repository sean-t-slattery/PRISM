# Dashboard Overhaul Frontend Data Flow

## Purpose
Define how frontend panels consume Workstream 8 backend endpoints backed by canonical ETL JSON.

## Data flow

1. Frontend app boots.
2. Call `GET /health` for backend/data readiness indicator.
3. Load static registries:
   - `GET /api/strategy-registry`
   - `GET /api/strategy-summaries`
   - `GET /api/markets`
4. On market selection:
   - Playback chart: `GET /api/market/{market_id}/playback?range={day|week|full}`
   - Orderbook panel: `GET /api/market/{market_id}/orderbook?range={day|week|full}`
   - Trades table: `GET /api/market/{market_id}/trades`
5. On PnL tab:
   - Portfolio/filtered series: `GET /api/pnl/cumulative?...`
   - Strategy detail: `GET /api/pnl/strategy/{strategy_id}`
6. Leakage diagnostics:
   - `GET /api/leakage-boundaries?market_id={optional}`

## Error handling contract

- Frontend should inspect `ok`.
- If `ok=false`, display `error.code` + user-safe fallback text.
- For `MISSING_CANONICAL_DATA`, show "Data pipeline not yet materialized" state.
- For `INVALID_RANGE`, reset selector to default `day`.

## Caching guidance

- Cache registry and summary endpoints (session-level).
- Cache market-range payloads by key: `{market_id}:{range}:{resource}`.
- Avoid background refreshes requiring external network; backend is file-backed.
