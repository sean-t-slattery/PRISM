# PHASE19_STATE_TRANSITION_AUDIT

## Scope
- File-backed persistence under `runs/phase19_state/` with atomic JSON writes and durable JSONL journal appends.
- Restart/resume with dedupe guard via persisted idempotency keys.

## Transition Evidence
- first_resume.applied_fills: `1`
- first_resume.skipped_duplicates: `0`
- second_resume.applied_fills: `0`
- second_resume.skipped_duplicates: `1`
- final_cash: `995.8`
- final_unrealized_pnl: `0.35`

## Idempotency Result
- Duplicate replay of the same fill id (`fill-abc-123`) after restart was skipped and not double-booked.
