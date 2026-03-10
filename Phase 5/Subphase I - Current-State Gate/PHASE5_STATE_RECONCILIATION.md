# Phase 5 State Reconciliation (Integrated Pass 4)

Generated: 2026-03-10T23:48:38.928426

## Scope-labeled resolved counts (reconciled)
- **Baseline inherited (finalized+ingested resolved dataset): 100**
- **Post-V2 canonical resolved (still finalized+ingested): 100**
- **Current working resolved (baseline + V3 deterministic finalized-only not-yet-ingested selection): 160 = 100 + 60**
- **Gate-eligible linked count (optimization/simulation continuity scope; not a resolved-market count): 150**

## Why 100 vs 200 happened
The "200" figure belonged to **strategy simulation rows** (200 simulated strategy IDs), not canonical resolved market rows. Mixing these scopes caused the discrepancy.

### Correct scope labels
1. **Resolved-market scope**: 100 inherited; 160 working only after explicit V3 +60 selection.
2. **Strategy-simulation scope**: 200 simulated rows (raw), 150 linked gate-eligible.

## Hard-rule outcomes
- +60 V3 expansion execution: **ACHIEVED** (20 tennis + 20 hockey + 20 soccer) using deterministic top-volume finalized-only selection from not-yet-ingested candidates.
- Proxy breadth caveat: `crosscategory_unknown` is treated as proxy taxonomy and **not** clean category breadth.
- Horizon diversity constraint: non-intraday=0 in current registry slices is a **source constraint**, not backlog.
- Gate-facing metrics use linked-only simulation table; orphan sims excluded from gate calculation.
