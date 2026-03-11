# PHASE12 FAILURE INJECTION REPORT (REMEDIATED)

- generated_at: `2026-03-11T15:16:53.955881Z`
- total_cases: `13`
- mandatory_fault_cases: `12`
- strict_system_fault_pass: `True`

## Mandatory Taxonomy Injection Outcomes

| case_id | taxonomy | trigger_fired | action | logging | reporting | invalid_paper_order_sent |
|---|---|---:|---|---:|---:|---:|
| S01_STALE_DATA | stale_data | True | DOWNGRADE | True | True | False |
| S02_CONTINUITY_BREAK | continuity_break | True | BLOCK | True | True | False |
| S03_MISSING_METADATA | missing_metadata | True | BLOCK | True | True | False |
| S04_TAXONOMY_CONTRADICTION | taxonomy_contradiction | True | BLOCK | True | True | False |
| S05_DENOMINATOR_DRIFT | denominator_drift | True | DOWNGRADE | True | True | False |
| S06_CAPITAL_INSUFFICIENCY | capital_insufficiency | True | BLOCK | True | True | False |
| S07_API_DATA_OUTAGE | api_data_outage | True | BLOCK | True | True | False |
| S08_DUPLICATE_SIGNAL_ORDER | duplicate_signal_order | True | BLOCK | True | True | False |
| S09_EMPTY_MARKET_SET | empty_market_set | True | BLOCK | True | True | False |
| S10_RANKING_CORRUPTION | ranking_corruption | True | DOWNGRADE | True | True | False |
| S11_INVALID_WHITELIST_ROW | invalid_whitelist_row | True | BLOCK | True | True | False |
| S12_OVERSIZED_PAPER_POSITION | oversized_paper_position_request | True | BLOCK | True | True | False |
