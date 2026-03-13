# DASHBOARD_OVERHAUL_ORDERBOOK_INGESTION_REPORT

## Inputs ingested
1. `archive/excel_data/orderbook_data.csv` (full-depth arrays, 8 markets)
2. `runs/STAGE3C_20260306T054554Z/live_kalshi/orderbook_best_quotes.jsonl` (best quote snapshots, 10 rows)
3. Resolved market set: `runs/STAGE3C_20260306T054554Z/stage6/RESOLVED_MARKET_LABELS.csv`

## Normalization output
- Canonical table: `dashboard_overhaul/data/orderbook_snapshots.csv`
- Fields include `market_id`, `snapshot_time`, `depth_type`, and full-depth arrays when available.

## Coverage result (resolved markets)
- Resolved markets under test: **7**
- Full-depth available for resolved IDs: **0 / 7**
- Best-quote-only available for resolved IDs: **7 / 7**
- Gap detail: see `DASHBOARD_OVERHAUL_ORDERBOOK_GAP_REPORT.csv`

## Hard-rule compliance note
Full-depth is **not** being claimed for the resolved Stage3C markets. Current dashboard data marks these markets as `BEST_ONLY` depth coverage.
