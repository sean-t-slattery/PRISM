# Settlement Linkage Validation Report (P3-M2)

## Inputs
- Targeted universe: `/home/node/.openclaw/workspace/kalshi-data/optimized_contract_universe.json`
- Linkage plan semantics: `/home/node/.openclaw/workspace/prism-director/P3_M2_EXECUTION_PLAN.md`
- Gate definitions: `/home/node/.openclaw/workspace/prism-director/P3_M2_LINKAGE_GATES.json`
- Settlement source used: `/home/node/.openclaw/workspace/kalshi-data/targeted_contracts.json`
- Registry output: `/home/node/.openclaw/workspace/kalshi-data/contract_settlement_registry.csv`

## Required Stats
- **Total contracts:** 30
- **With settlement timestamps:** 0
- **With final outcomes:** 0
- **Unresolved:** 30
- **Excluded:** 30
- **Coverage % (resolved / total):** 0.00%

## Explicit Classification (requested)
- **resolved:** 0
- **live:** 30
- **missing-metadata:** 0
- **excluded-unsuitable:** 30

Classification semantics:
- `resolved`: deterministic ticker linkage + realized final outcome + settlement timestamp present.
- `live`: deterministic ticker linkage exists, but market still active/open with no realized settlement.
- `missing-metadata`: linkage present/expected but realized settlement fields are incomplete/unavailable.
- `excluded-unsuitable`: not eligible for settlement-grounded strategy scoring in this run (anything not `resolved`).

## Evaluable Fraction for Strategy Universe
- **Evaluable contracts for settlement-grounded scoring:** 0 / 30
- **Evaluable fraction:** 0.00%

## Proxy Separation / Residual Limitation
- Final strategy evaluation path is constrained to **verified settlement linkage only** (`resolution_status=RESOLVED`).
- **Proxy outcomes are not used** in final scoring and are treated as a separate diagnostic-only stream.
- Residual limitation in this run: **0 resolved contracts** means post-hoc strategy evaluation cannot run on realized outcomes.

## Gate Evaluation
| Gate | Status | Detail |
|---|---|---|
| LNK_COVERAGE_001 | FAIL | resolved_rows/total_rows = 0/30 = 0.0 (threshold >= 0.95) |
| LNK_AMBIGUITY_001 | PASS | (ambiguous+conflict)/total_rows = (0+0)/30 = 0.0 (threshold <= 0.0) |
| LNK_LABEL_001 | BLOCKED | rows_scored_with_realized_label/rows_scored_total = 0/0 = UNCOMPUTABLE (threshold = 1.0) |
| LNK_LABEL_002 | BLOCKED | rows_scored_with_proxy_or_non_realized_source/rows_scored_total = 0/0 = UNCOMPUTABLE (threshold = 0.0) |

## Gate Decision
**BLOCKED**

## Blocker List
- No verified realized-settlement contracts available (rows_scored_total=0); required label gates uncomputable per missing_data_policy.
- Coverage gate below threshold: resolved_rows/total_rows < 0.95.
