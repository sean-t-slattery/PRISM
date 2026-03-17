# PHASE18_AUTOMATION_LOGGING_SPEC

## Primary structured log
- Path: `runs/phase18/cron_execution.log.jsonl`
- Writer: `scripts/phase18/write_structured_log.py`
- One JSON object per cycle

## Required fields (from runner)
- `run_id`
- `phase` (`phase18_automation_cycle`)
- `trigger_source`
- `status`
- `failure_reason`
- `required_paths`
- `freshness_summary`
- `phase20` summary (`global_severity`, `global_action`, `allow_strategy_output`)
- `phase21` summary (`transition_count`, `quarantine_count`, `research_queue_count`)
- `paper_only` (true)
- `artifacts`
- `state_path`
- `manifest_path`
- `ts_utc`
- `checksum_marker` (sha256 of normalized record)

## Evidence linkage
- Log record `run_id` must map to:
  - `runs/phase18/evidence/<run_id>/cycle_result.json`
  - `runs/phase20_reliability/<run_id>/decision.json`
  - `runs/phase21_lifecycle/<run_id>/lifecycle_summary.json`

## Integrity expectation
- `checksum_marker` is append-time integrity marker for record-level tamper detection support.
