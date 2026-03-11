# PHASE12 RECOVERY REPORT (REMEDIATED)

Recovery policy used: BLOCK cases are quarantined for manual remediation; DOWNGRADE cases are demoted to non-trading advisory mode until corrected.

| taxonomy | recovery_action | evidence_source |
|---|---|---|
| stale_data | trigger -> block/downgrade, append incident log, require clean rerun gate | PHASE12_SYSTEM_LEVEL_FAULT_EVIDENCE.jsonl |
| continuity_break | trigger -> block/downgrade, append incident log, require clean rerun gate | PHASE12_SYSTEM_LEVEL_FAULT_EVIDENCE.jsonl |
| missing_metadata | trigger -> block/downgrade, append incident log, require clean rerun gate | PHASE12_SYSTEM_LEVEL_FAULT_EVIDENCE.jsonl |
| taxonomy_contradiction | trigger -> block/downgrade, append incident log, require clean rerun gate | PHASE12_SYSTEM_LEVEL_FAULT_EVIDENCE.jsonl |
| denominator_drift | trigger -> block/downgrade, append incident log, require clean rerun gate | PHASE12_SYSTEM_LEVEL_FAULT_EVIDENCE.jsonl |
| capital_insufficiency | trigger -> block/downgrade, append incident log, require clean rerun gate | PHASE12_SYSTEM_LEVEL_FAULT_EVIDENCE.jsonl |
| api_data_outage | trigger -> block/downgrade, append incident log, require clean rerun gate | PHASE12_SYSTEM_LEVEL_FAULT_EVIDENCE.jsonl |
| duplicate_signal_order | trigger -> block/downgrade, append incident log, require clean rerun gate | PHASE12_SYSTEM_LEVEL_FAULT_EVIDENCE.jsonl |
| empty_market_set | trigger -> block/downgrade, append incident log, require clean rerun gate | PHASE12_SYSTEM_LEVEL_FAULT_EVIDENCE.jsonl |
| ranking_corruption | trigger -> block/downgrade, append incident log, require clean rerun gate | PHASE12_SYSTEM_LEVEL_FAULT_EVIDENCE.jsonl |
| invalid_whitelist_row | trigger -> block/downgrade, append incident log, require clean rerun gate | PHASE12_SYSTEM_LEVEL_FAULT_EVIDENCE.jsonl |
| oversized_paper_position_request | trigger -> block/downgrade, append incident log, require clean rerun gate | PHASE12_SYSTEM_LEVEL_FAULT_EVIDENCE.jsonl |
