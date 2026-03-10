# Resolved Expansion Delta Report

## Before/After core counts
- Total resolved rows: **80 -> 200** (Δ +120)
- Unique tickers: **80 -> 200** (Δ +120)
- Unique events: **59 -> 175** (Δ +116)

## Coverage deltas
- Family coverage: **2 -> 6** (Δ +4)
- Category coverage: **2 -> 2** (Δ 0)
- Horizon-bucket coverage: **2 -> 2** (Δ 0)
- Liquidity-profile coverage: **2 -> 2** (Δ 0)
- Contract-type coverage: **1 -> 1** (Δ 0)

## Metadata enrichment / join coverage
- Legacy baseline join coverage: **1.2% (1/80)**
- Baseline V2 join coverage: **1.2% (1/80)**
- Effective post-expansion join coverage: **60.5% (121/200)**

## Added non-SGP families (targeted resolved-first)
- sports_nba_player_points
- sports_nba_spread
- sports_nba_player_assists
- sports_nba_player_rebounds
(plus higher depth in sports_nba_total_points)

## Explicit unknowns and thin support
- Missing metadata rows: **79/200**
- Unknown family/category rows: **0/200**
- Thin-support cell(s):
  - sports_basketball | sports_nba_player_rebounds | obs=20 | thin
