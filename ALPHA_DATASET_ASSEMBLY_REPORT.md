# ALPHA DATASET ASSEMBLY REPORT

## Outputs
- Resolved dataset: `/home/node/.openclaw/workspace/prism-data/resolved_alpha_dataset.csv`
- Live dataset: `/home/node/.openclaw/workspace/prism-data/live_alpha_dataset.csv`

## Assembly Rules Enforced
- Strict track separation: resolved and live datasets were built independently and not blended.
- No fake reconstruction: rows missing required joins were flagged or excluded; no synthetic outcomes created.
- No proxy outcomes in resolved scoring context: resolved dataset includes only realized YES/NO outcomes from resolved_market_history.

## Counts & Split
- Resolved rows: **100** across **100** contracts
- Live rows: **30** across **30** contracts
- Resolved-live split (rows): **100 / 30**

## Exclusions
- Resolved source rows total: 100
- Excluded (non-final outcome or missing settlement truth): 0
- Excluded (missing posterior join at exact ticker+timestamp): 0
- Live track: no exclusions for missing outcome (expected by design); outcomes are intentionally absent.

## Null Audit
### Resolved nulls (column -> count)
- market_ticker: 0
- timestamp: 0
- market_probability: 0
- posterior_probability: 0
- posterior_uncertainty: 0
- edge: 0
- settlement_timestamp: 0
- final_outcome: 0
- event_category: 0
- liquidity: 0
- volume: 0
- source_tags: 0
- data_quality_flag: 0
### Live nulls (column -> count)
- market_ticker: 0
- timestamp: 0
- market_probability: 0
- posterior_probability: 0
- posterior_uncertainty: 0
- edge: 0
- event_category: 0
- liquidity: 0
- volume: 0
- source_tags: 0
- data_quality_flag: 0
- live_status: 0
- temporal_depth_metrics: 0

## Category Coverage
- Resolved: {'CROSSCATEGORY': 100}
- Live: {'CROSSCATEGORY': 28, 'SPORTS': 2}

## Per-Contract Temporal Depth (Live)
- Snapshot count mean/min/max: **5.00 / 5 / 5**
- Contracts meeting >=3 snapshots: **30/30**
- Contracts meeting >=5 snapshots: **30/30**
- Full depth metadata is embedded per row in `temporal_depth_metrics` JSON.

## Downstream Analysis Validity by Track
- Resolved track (final scoring, calibration, hit-rate, realized PnL backtests): **VALID**
- Rationale: contains realized outcomes and settlement timestamps; no proxy labels used.
- Live track (signal monitoring, edge ranking, execution queueing, drift checks): **VALID**
- Rationale: contains contemporaneous market/posterior states with depth metadata and explicit live status; no fabricated outcomes.

## Gate Recommendation
**PASSED**