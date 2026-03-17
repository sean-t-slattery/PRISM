# PHASE18_MULTI_RUN_EXECUTION_SUMMARY

## Run set
| run_id | trigger_source | cycle_status | failure_reason | phase20_severity | phase20_action | allow_strategy_output | phase21_demote_count | phase21_quarantine_count |
|---|---|---|---|---|---|---|---:|---:|
| phase18-scheduled-warn-20260316T0219Z | scheduled | success |  | WARN | DEGRADE | true | 1 | 0 |
| phase18-scheduled-alert-20260316T0219Z | scheduled | success |  | ALERT | ALERT | true | 1 | 0 |
| phase18-scheduled-safestop-20260316T0219Z | scheduled | success |  | SAFE_STOP | SAFE_STOP | false | 0 | 1 |
| phase18-scheduled-failclosed-20260316T0219Z | scheduled | failure | health_precheck_failed | WARN | DEGRADE | true | 1 | 0 |

## Key observations
- Three canonical scheduled-cycle proofs exist (WARN/ALERT/SAFE_STOP lanes).
- One fail-closed proof exists with non-zero exit and durable failure artifact chain.
- SAFE_STOP in this context is governance/safety output only (paper-only boundary preserved).

## Artifact roots
- `runs/phase18/evidence/<run_id>/`
- `runs/phase20_reliability/<run_id>/`
- `runs/phase21_lifecycle/<run_id>/`
