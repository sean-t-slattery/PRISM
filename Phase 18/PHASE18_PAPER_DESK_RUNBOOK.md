# PHASE18_PAPER_DESK_RUNBOOK

## Preconditions
- Run from repo root: `/repo/prism/PRISM`
- Python environment with project deps available
- Paper-only mode (default)

## Canonical command
- `python scripts/run_phase18_paper_desk_cycle.py --repo-root . --run-id <run_id> --trigger-source scheduled`

## Optional controls
- `--freshness-sla-seconds <seconds>` to tune stale-path precheck threshold
- `--required-path <path>` (repeatable) to set explicit precheck set

## Post-run checks
1. `runs/phase18/evidence/<run_id>/cycle_result.json`
2. `runs/phase20_reliability/<run_id>/decision.json`
3. `runs/phase21_lifecycle/<run_id>/lifecycle_summary.json`
4. `runs/phase18/cron_execution.log.jsonl`

## Fail-closed handling
- If precheck fails, runner returns non-zero (observed: `2`) with `failure_reason=health_precheck_failed`.
- Do not bypass by changing required paths silently; investigate and remediate inputs first.

## Explicit non-goals
- No live order placement
- No profitability claims
- No promotion to production from this runbook alone
