# PHASE18_PHASE19_21_INTEGRATION_NOTES

## Purpose
Document how Phase 19/20/21 packages are wired into the canonical scheduled paper-cycle entrypoint.

## Canonical scheduled path
- Entrypoint: `scripts/run_phase18_paper_desk_cycle.py`
- Module runner: `scripts/phase18/run_paper_desk_cycle.py`

## Integration wiring (paper-only)
1. **Phase 18 precheck** runs first and writes:
   - `runs/phase18/evidence/<run_id>/health_precheck.json`
2. **Phase 20 monitor evaluation** runs inside same cycle using paper-derived metrics and writes:
   - `runs/phase20_reliability/<run_id>/monitor_input.json`
   - `runs/phase20_reliability/<run_id>/decision.json`
   - `runs/phase20_reliability/<run_id>/monitor_results.json`
3. **Phase 21 lifecycle evaluation** runs after Phase 20 and writes:
   - `runs/phase21_lifecycle/<run_id>/lifecycle_input.json`
   - `runs/phase21_lifecycle/<run_id>/lifecycle_transitions.csv`
   - `runs/phase21_lifecycle/<run_id>/lifecycle_audit.jsonl`
   - `runs/phase21_lifecycle/<run_id>/lifecycle_summary.json`
4. **Integrated evidence doc** per run:
   - `runs/phase18/evidence/<run_id>/phase19_20_21_integration_evidence.md`

## Scope limits
- No live order placement is invoked.
- No live-trading path is added.
- Lifecycle outputs are governance transitions only.
- Phase 19 is referenced for state/attribution evidence; this scheduled runner does not assert Phase 19 completion.

## Conservative status
- Integration wiring is implemented and emits structured artifacts under `runs/`.
- Phase completion claims remain governed by phase-specific evidence and sign-off documents.
