# CONTINUITY_AUDIT_PHASE5_V2

Generated: 2026-03-10 America/Chicago

## Scope
Continuity repair pass executed on optimization↔simulation linkage with hard rule enforcement: **no gate-facing metric may use orphan simulations**.

## Orphan Classification (n=50)
- recoverably_mappable: **6**
- invalid_extra_output: **44**
- ambiguous_exclude: **0**

Repair rule applied:
- recoverably mappable IDs were deterministically mapped to a single optimization canonical ID when exactly one non-orphan optimization sibling existed for the same stem (excluding `_pc*`).
- these repaired aliases were still excluded from gate-facing aggregation to prevent alias double counting.

## Continuity Metrics (Before → After gate-safe recompute)
- Simulated IDs (raw): **200**
- Linked IDs usable for gate metrics: **150**
- Orphan IDs excluded from gate metrics: **50**
- Simulation linkage rate: **75.0%** → **75.0%**
- Tested→Full-chain coverage (gate-safe): **15.53%**

Simulation-facing summary:
- median ROI: **0.0248** (raw) → **0.0277** (linked-only)
- p10 ROI: **0.0148** (raw) → **0.0185** (linked-only)
- mean ROI: **0.055962** (raw) → **0.069416** (linked-only)
- total net pnl: **55970.0** (raw) → **52070.24** (linked-only)

## Trade Placement Validity
- `gate_facing_uses_orphan_sims = FALSE`
- continuity completeness criterion (`full_chain_ids == tested_ids`) remains **FAILED** (150 vs 966).
- trade-placement validity remains **BLOCKED**: `INVALID_CONTINUITY_INCOMPLETE`.

## Artifacts
- `/home/node/.openclaw/workspace/prism-data/OPT_TO_SIM_ID_MAP_V2.csv`
- `/home/node/.openclaw/workspace/prism-data/SIMULATION_COVERAGE_REPORT_V2.csv`
