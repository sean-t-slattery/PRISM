# PHASE18_FAIL_CLOSED_SCHEDULED_CASES

## Scheduled fail-closed demonstration
- run_id: `phase18-scheduled-failclosed-20260316T0219Z`
- command:
  - `python scripts/run_phase18_paper_desk_cycle.py --repo-root . --run-id phase18-scheduled-failclosed-20260316T0219Z --trigger-source scheduled --freshness-sla-seconds 999999999 --required-path runs/phase18/test_inputs/does_not_exist.txt`
- observed exit code: `2`

## Required fail-closed evidence chain
1. `runs/phase18/evidence/phase18-scheduled-failclosed-20260316T0219Z/health_precheck.json`
   - contains missing required path; `overall_ok=false`
2. `runs/phase18/evidence/phase18-scheduled-failclosed-20260316T0219Z/cycle_result.json`
   - `status=failure`
   - `failure_reason=health_precheck_failed`
3. `runs/phase18/cron_execution.log.jsonl`
   - failure record for this run_id with checksum marker
4. `runs/phase18_automation_state.json`
   - history append + last_run update
5. `PAPER_RUN_MANIFEST.json`
   - run recorded with failure status

## Conservative interpretation
- This demonstrates fail-closed orchestration behavior.
- It does not validate market edge, execution quality, or live trading viability.
