# RESOLVED_UNIVERSE_REPORT

## Step 2 Status
Resolved-market candidate universe constructed with **settled split logic** and kept **parallel-only**.

- Output JSON: `/home/node/.openclaw/workspace/kalshi-data/resolved_contract_universe.json`
- Replaces primary live targeted universe: **No** (`does_replace_primary_universe=false`)

## Access plan / cutoff logic applied
Using Step 1 validated split:
- cutoff_ts: `1773115133` (`2026-03-10T03:58:53Z`)
- live settled family: `status=settled&min_close_ts=cutoff_ts`
- older historical settled family: `status=settled&max_close_ts=cutoff_ts-1`

## Source family counts
- fetched_live: **200**
- fetched_historical: **200**
- qualified_live: **200**
- qualified_historical: **200**

## Quality filtering outcomes
- Excluded missing essential fields: **0**
- Excluded non yes/no final outcome: **0**
- Excluded non-terminal records: **0**
- Excluded due to primary-universe overlap: **0**

Quality gates used:
1. Terminal settled status (`finalized|determined|settled|closed`)
2. `final_outcome in {yes,no}`
3. Required fields present (`ticker`, `title`, `close_time`)
4. Clear outcome definition via non-empty market title
5. Exclude primary live-targeted universe overlap

## Final usable resolved count
- Final selected resolved contracts: **80**
- selected_by_source_endpoint_type:
  - live: **40**
  - historical: **40**

Target check: **met** (>=30, and within preferred 50-100 range).

## Required per-contract schema
Each selected resolved contract includes:
- `market_ticker`
- `event_ticker` (if available)
- `market_title`
- `settlement_timestamp`
- `final_outcome`
- `source_endpoint_type` (`live|historical`)
- `inclusion_reason`
