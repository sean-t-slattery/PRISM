# PHASE20_RUN_BACKED_MONITOR_EVIDENCE

## Scope
Run-backed monitor evidence from integrated Phase 18 scheduled-cycle executions (not fixture-only).

Paper-only boundary preserved. No live trading actions.

## Integrated run evidence

| run_id | source_run | decision_path | global_severity | global_action | allow_strategy_output | manual_reset_required |
|---|---|---|---|---|---|---|
| phase18-scheduled-warn-20260316T0219Z | scheduled wrapper run | runs/phase20_reliability/phase18-scheduled-warn-20260316T0219Z/decision.json | WARN | DEGRADE | true | false |
| phase18-scheduled-alert-20260316T0219Z | scheduled wrapper run | runs/phase20_reliability/phase18-scheduled-alert-20260316T0219Z/decision.json | ALERT | ALERT | true | false |
| phase18-scheduled-safestop-20260316T0219Z | scheduled wrapper run | runs/phase20_reliability/phase18-scheduled-safestop-20260316T0219Z/decision.json | SAFE_STOP | SAFE_STOP | false | true |
| phase18-scheduled-failclosed-20260316T0219Z | scheduled wrapper run (precheck failure case) | runs/phase20_reliability/phase18-scheduled-failclosed-20260316T0219Z/decision.json | WARN | DEGRADE | true | false |

## WARN/ALERT/SAFE_STOP demonstration paths
- WARN: `runs/phase20_reliability/phase18-scheduled-warn-20260316T0219Z/decision.json`
- ALERT: `runs/phase20_reliability/phase18-scheduled-alert-20260316T0219Z/decision.json`
- SAFE_STOP: `runs/phase20_reliability/phase18-scheduled-safestop-20260316T0219Z/decision.json`

## Conservative interpretation
- Demonstrates monitor policy execution and gating decisions on integrated runs.
- Does not claim predictive validity or profitability.
