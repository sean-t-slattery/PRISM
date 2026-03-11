# Resolved Market Expansion Plan (Phase 5 / Sub-phase B)

## Scope and backbone
- Primary backbone retained: **resolved-track contracts** only.
- Data inputs limited to existing local artifacts (no broad crawl):
  - `kalshi-data/resolved_contract_universe.json`
  - `kalshi-data/contracts.json`
  - `prism-data/resolved_alpha_dataset.csv`

## Current resolved support snapshot
- Resolved rows analyzed: **80**
- Unique market tickers: **80**
- Unique events: **59**
- Family concentration: **{'sports_sgp_crosscategory': 79, 'sports_nba_total_points': 1}**
- Missing metadata rows: **79**

## Thin-support zones likely to create artifact alpha
- crosscategory_unknown | sports_sgp_crosscategory | unknown | thin: obs=4, unique_markets=4, unique_events=4, support=critical_thin, risk=HIGH
- sports_basketball | sports_nba_total_points | 8-30d | thin: obs=1, unique_markets=1, unique_events=1, support=critical_thin, risk=HIGH

## Expansion priorities (resolved-first)
1. Family diversification: add resolved contracts from >=4 additional non-SGP families (rates, macro, elections, weather).
2. Horizon balancing: targeted resolved adds for 8-30d and 31d+ buckets.
3. Liquidity stratification: per-family quotas across thin/moderate/deep liquidity profiles.
4. Contract-type diversification: include non-binary structures when resolved and available.
5. Dedup guardrails: dedup on (event_ticker, normalized_title) to prevent repeated-variant leakage.

## Execution guardrails
- No abusive crawl; use targeted, family-specific resolved filters only.
- Preserve lineage tags into downstream alpha tables.
- Block production weighting for cells with support_depth in {thin, critical_thin}.