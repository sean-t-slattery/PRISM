# PHASE18_AUTOMATION_FAILURE_POLICY

## Fail-closed principle
If required precheck inputs are missing or stale beyond SLA, automation must record failure and return non-zero.

## Implemented behavior
- `run_health_precheck` determines `overall_ok`
- cycle status is set to `failure` when `overall_ok=false`
- `failure_reason=health_precheck_failed`
- process exit code observed as `2`
- failure is persisted to:
  - `runs/phase18/evidence/<run_id>/cycle_result.json`
  - `runs/phase18/cron_execution.log.jsonl`
  - `runs/phase18_automation_state.json`
  - `PAPER_RUN_MANIFEST.json`

## Demonstrated failure proof
- run_id: `phase18-scheduled-failclosed-20260316T0219Z`
- missing required path: `runs/phase18/test_inputs/does_not_exist.txt`
- observed: non-zero exit + durable failure artifacts

## Guardrails
- Do not reclassify a failure run as success manually.
- Do not suppress missing-path checks to force green status.
