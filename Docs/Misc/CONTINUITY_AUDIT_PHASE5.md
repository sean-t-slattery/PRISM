# CONTINUITY_AUDIT_PHASE5

Generated: 2026-03-10 15:03 America/Chicago

## Canonical ID Chain Enforced
`signal_id -> strategy_spec_id -> optimization_id -> simulation_id -> gate_artifact_id`

- signal_id: `SIG::resolved_alpha_dataset`
- gate_artifact_id: `TRADE_PLACEMENT_GATE_DECISION::2026-03-10`
- hard rule: final trade-placement artifact validity is **INVALID** unless continuity is complete.

## Coverage Metrics
- Tested strategy IDs: **966**
- Leakage removed: **546**
- Retained after leakage: **420**
- Optimized IDs: **150**
- Simulated IDs: **200**
- Unsupported simulated IDs (no optimization link): **50**
- Full-chain covered IDs: **150**
- Dropped before simulation: **766**

Percentages:
- Retained→Optimization coverage: **35.71%**
- Retained→Simulation coverage: **47.62%**
- Tested→Full-chain coverage: **15.53%**
- Simulation IDs with optimization linkage: **75.00%**

## Set Declarations (Explicit)
- tested: 966 IDs (full membership in `SIMULATION_COVERAGE_REPORT.csv`, metric `set_tested_ids`)
- simulated: 200 IDs (`set_simulated_ids`)
- dropped: 766 IDs (`set_dropped_ids`)
- leakage-removed: 546 IDs (`set_leakage_removed_ids`)
- unsupported: 50 IDs (`set_unsupported_ids`)
- promoted_to_optimization: 150 IDs (`set_promoted_to_optimization_ids`)
- promoted_to_simulation: 200 IDs (`set_promoted_to_simulation_ids`)
- promoted_to_gate_valid_chain: 150 IDs (`set_promoted_to_gate_valid_chain_ids`)
- promoted_to_trade_placement: 0 IDs (`set_promoted_to_trade_placement_ids`)

## Continuity Decision
- Continuity completeness criterion (`full_chain_ids == tested_ids` and `unsupported == 0`): **FAILED**
- Trade-placement artifact validity under hard rule: **INVALID_CONTINUITY_INCOMPLETE**
- Therefore any final trade-placement artifact cannot be considered valid in this phase.

## Artifacts Produced
- `/home/node/.openclaw/workspace/prism-data/OPT_TO_SIM_ID_MAP.csv`
- `/home/node/.openclaw/workspace/prism-data/SIMULATION_COVERAGE_REPORT.csv`
- `/home/node/.openclaw/workspace/prism-director/CONTINUITY_DIAGNOSTICS.md`
