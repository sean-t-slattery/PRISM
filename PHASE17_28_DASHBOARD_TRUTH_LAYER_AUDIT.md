# PHASE17_28_DASHBOARD_TRUTH_LAYER_AUDIT

## Scope
Audit of dashboard truth-layer provenance and semantic drift risk through Phase 28 pre-demo decision surface.

## Findings
- Mixed provenance persists across dashboard-facing sources:
  - run-backed primitives (phase18/20/21/27)
  - policy/spec-derived statuses (phase22/23/24/28)
  - stage-bound reconstructed dataset (`dashboard_overhaul/data/execution_state_primitives.json`)
- Highest operator risk is over-trusting reconstructed/stale demo state as current desk truth.

## Lineage check
Trade/Event -> Position/Ledger/Journal -> Reconciliation -> Dashboard mapping is strong for phase19 canonical runs and contention harness outputs.
However, the older dashboard_overhaul data file is not auto-bound to latest canonical run outputs.

## Mitigations applied in this pass
- Added field-level provenance matrix (`PHASE17_28_DASHBOARD_FIELD_PROVENANCE_MATRIX.csv`).
- Added operator warning specification (`PHASE17_28_OPERATOR_BOUNDARY_AND_WARNING_SPEC.md`).
- Superseded earlier 17-24-only mapping for pre-demo adjudication purposes.

## Pre-demo adequacy judgement
- Dashboard truth-layer risk is **reduced to acceptable for pre-demo** if warnings/labels are enforced.
- Dashboard is still not claimed as full desk-grade single-source-of-truth for unrestricted operations.
