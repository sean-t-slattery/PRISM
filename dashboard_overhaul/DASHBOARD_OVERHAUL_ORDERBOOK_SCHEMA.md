# DASHBOARD_OVERHAUL_ORDERBOOK_SCHEMA

## Canonical table
`dashboard_overhaul/data/orderbook_snapshots.csv`

## Columns
- `market_id` (string, canonical market identifier)
- `event_ticker` (string|null)
- `snapshot_time` (ISO timestamp)
- `yes_prices` (serialized array|null)
- `yes_sizes` (serialized array|null)
- `no_prices` (serialized array|null)
- `no_sizes` (serialized array|null)
- `best_bid` (float|null)
- `best_ask` (float|null)
- `depth_type` (`FULL_DEPTH_ARCHIVE` | `BEST_QUOTE_ONLY`)

## Constraints
- `market_id` must be non-null.
- `depth_type=FULL_DEPTH_ARCHIVE` requires populated ladder arrays.
- `depth_type=BEST_QUOTE_ONLY` may have null ladder arrays.
- Null `best_bid/best_ask` is allowed but must be retained as explicit missingness.

## Linkage keys
- To market registry: `market_id`
- To trade markers: `market_id` + nearest `snapshot_time`
- To playback series: `market_id` + time-range filters
