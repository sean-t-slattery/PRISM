# PHASE18_CRON_EXECUTION_PROOF

## Scope
Run-backed proof for the canonical scheduled-cycle entrypoint:
- `scripts/run_phase18_paper_desk_cycle.py` (wrapper)
- delegates to `scripts/phase18/run_paper_desk_cycle.py`

All evidence here is paper-only. No live orders or live trading actions.

## Canonical scheduled-cycle proofs (3)

### Proof 1 — WARN lane
- run_id: `phase18-scheduled-warn-20260316T0219Z`
- command:
  - `python scripts/run_phase18_paper_desk_cycle.py --repo-root . --run-id phase18-scheduled-warn-20260316T0219Z --trigger-source scheduled --freshness-sla-seconds 999999999 --required-path runs/phase18/test_inputs/warn_anchor.txt`
- cycle result: `status=success`
- monitor decision: `global_severity=WARN`, `global_action=DEGRADE`, `allow_strategy_output=true`
- evidence:
  - `runs/phase18/evidence/phase18-scheduled-warn-20260316T0219Z/cycle_result.json`
  - `runs/phase20_reliability/phase18-scheduled-warn-20260316T0219Z/decision.json`
  - `runs/phase21_lifecycle/phase18-scheduled-warn-20260316T0219Z/lifecycle_summary.json`

### Proof 2 — ALERT lane
- run_id: `phase18-scheduled-alert-20260316T0219Z`
- command:
  - `python scripts/run_phase18_paper_desk_cycle.py --repo-root . --run-id phase18-scheduled-alert-20260316T0219Z --trigger-source scheduled --freshness-sla-seconds 999999999 --required-path runs/phase18/test_inputs/alert_anchor.txt`
- cycle result: `status=success`
- monitor decision: `global_severity=ALERT`, `global_action=ALERT`, `allow_strategy_output=true`
- evidence:
  - `runs/phase18/evidence/phase18-scheduled-alert-20260316T0219Z/cycle_result.json`
  - `runs/phase20_reliability/phase18-scheduled-alert-20260316T0219Z/decision.json`
  - `runs/phase21_lifecycle/phase18-scheduled-alert-20260316T0219Z/lifecycle_summary.json`

### Proof 3 — SAFE_STOP lane
- run_id: `phase18-scheduled-safestop-20260316T0219Z`
- command:
  - `python scripts/run_phase18_paper_desk_cycle.py --repo-root . --run-id phase18-scheduled-safestop-20260316T0219Z --trigger-source scheduled --freshness-sla-seconds 999999999 --required-path runs/phase18/test_inputs/safe_anchor.txt`
- cycle result: `status=success`
- monitor decision: `global_severity=SAFE_STOP`, `global_action=SAFE_STOP`, `allow_strategy_output=false`, `manual_reset_required=true`
- lifecycle result: `quarantine_count=1`, `research_queue_count=1`
- evidence:
  - `runs/phase18/evidence/phase18-scheduled-safestop-20260316T0219Z/cycle_result.json`
  - `runs/phase20_reliability/phase18-scheduled-safestop-20260316T0219Z/decision.json`
  - `runs/phase21_lifecycle/phase18-scheduled-safestop-20260316T0219Z/lifecycle_summary.json`

## Fail-closed proof (>=1)
- run_id: `phase18-scheduled-failclosed-20260316T0219Z`
- command:
  - `python scripts/run_phase18_paper_desk_cycle.py --repo-root . --run-id phase18-scheduled-failclosed-20260316T0219Z --trigger-source scheduled --freshness-sla-seconds 999999999 --required-path runs/phase18/test_inputs/does_not_exist.txt`
- observed exit code: `2`
- cycle result: `status=failure`, `failure_reason=health_precheck_failed`
- evidence:
  - `runs/phase18/evidence/phase18-scheduled-failclosed-20260316T0219Z/health_precheck.json`
  - `runs/phase18/evidence/phase18-scheduled-failclosed-20260316T0219Z/cycle_result.json`
  - `runs/phase18/cron_execution.log.jsonl`

## Conservative boundary
- A `status=success` here means the orchestration cycle ran and persisted artifacts.
- It does **not** mean strategy quality/performance was validated.
- SAFE_STOP evidence is a safety control demonstration only.
