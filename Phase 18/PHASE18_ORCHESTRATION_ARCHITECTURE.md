# PHASE18_ORCHESTRATION_ARCHITECTURE

## Canonical orchestration path
1. Wrapper entrypoint: `scripts/run_phase18_paper_desk_cycle.py`
2. Core runner: `scripts/phase18/run_paper_desk_cycle.py`
3. Precheck: `scripts/phase18/health_precheck.py`
4. State/manifest update: `scripts/phase18/update_manifests_state.py`
5. Structured log write: `scripts/phase18/write_structured_log.py`
6. Phase 20 reliability evaluation inside same cycle
7. Phase 21 lifecycle evaluation inside same cycle

## Artifact topology
- Phase 18 evidence:
  - `runs/phase18/evidence/<run_id>/health_precheck.json`
  - `runs/phase18/evidence/<run_id>/cycle_result.json`
  - `runs/phase18/evidence/<run_id>/phase19_20_21_integration_evidence.md`
- Phase 20 outputs:
  - `runs/phase20_reliability/<run_id>/monitor_input.json`
  - `runs/phase20_reliability/<run_id>/decision.json`
  - `runs/phase20_reliability/<run_id>/monitor_results.json`
- Phase 21 outputs:
  - `runs/phase21_lifecycle/<run_id>/lifecycle_input.json`
  - `runs/phase21_lifecycle/<run_id>/lifecycle_transitions.csv`
  - `runs/phase21_lifecycle/<run_id>/lifecycle_audit.jsonl`
  - `runs/phase21_lifecycle/<run_id>/lifecycle_summary.json`

## Control semantics
- `status` in `cycle_result.json` is controlled by precheck success/failure.
- Reliability/lifecycle run regardless, for governance evidence continuity.
- SAFE_STOP is represented in Phase 20 decision; it suppresses strategy output (`allow_strategy_output=false`) but does not imply live execution (paper-only).

## Boundary
- No live trading path is invoked.
- This architecture is orchestration and governance evidence only.
