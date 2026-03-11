# RESOLVED Settlement Linkage Validation Report (P3-M2E Step 4)

## Inputs
- Requested resolved universe input: `/home/node/.openclaw/workspace/kalshi-data/resolved_contract_universe.json` (**not found**)
- Deterministic source used: `/home/node/.openclaw/workspace/kalshi-data/contracts.json`
- Resolved-universe definition: `markets.status == "finalized"`

## Output
- `/home/node/.openclaw/workspace/prism-backtesting/resolved_contract_settlement_registry.csv`

## Coverage
- Resolved universe size: **103469**
- Included (true label + settlement timestamp): **102526**
- Excluded: **943**
- True-label evaluation coverage: **99.09%**

## Exclusion breakdown
- MISSING_OR_NON_BINARY_FINAL_OUTCOME: 943

## Field mapping
- `market_ticker` ← `ticker`
- `settlement_timestamp` ← `settlement_ts` (fallback: `close_time`)
- `final_outcome` ← `result` normalized to `YES/NO`
- `settlement_source` ← fixed provenance tag above
- `linkage_quality` ← `ticker_exact_deterministic`
- `exclusion_reason` ← explicit reason for missing/invalid linkage fields

## Validation
- Non-zero true-label coverage requirement: **SATISFIED**.
- Deterministic exact-key linkage only; no fuzzy joins.
