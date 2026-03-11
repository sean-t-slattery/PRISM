# Dataset Lineage Report (Phase 5 / Sub-phase B)

## Objective
Resolved-track expansion diagnostics with support-depth and artifact-alpha risk mapping.

## Source chain
1. `kalshi-data/resolved_contract_universe.json` (resolved seed)
2. `kalshi-data/contracts.json` (market metadata enrichment)
3. `prism-data/resolved_alpha_dataset.csv` (current resolved modeling context)

## Transform and aggregation
- Join on `market_ticker`.
- Derive taxonomy (`family`, `category`) and structure (`horizon_bucket`, `liquidity_profile`, `contract_type`).
- Compute dedup flags (`dup_by_ticker`, `dup_by_event_title`).
- Export coverage and support-audit CSVs.

## Dedup and lineage diagnostics
- Input rows: **80**
- Unique tickers: **80**
- Duplicate ticker rows: **0**
- Duplicate event/title rows: **0**
- Metadata join misses: **79**

## Key lineage risks
- Family concentration in crosscategory SGP contracts can inflate apparent alpha via structure reuse.
- Duplicate event/title variants can leak label information across train/eval slices.
- Sparse horizon and liquidity diversity weakens transportability.

## Recommended downstream controls
- Require minimum moderate support depth before family-level signal promotion.
- Penalize duplicate variants in attribution and model fitting.
- Keep resolved track as primary backbone; expand through targeted resolved pulls only.