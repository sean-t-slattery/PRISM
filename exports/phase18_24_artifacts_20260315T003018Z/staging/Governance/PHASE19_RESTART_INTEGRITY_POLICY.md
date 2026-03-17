# PHASE19_RESTART_INTEGRITY_POLICY.md

## Goal
Ensure no double-accounting, no missed fills, and deterministic state after restart/crash.

## Restart phases
1. **Boot classification**
   - Determine shutdown type: `clean`, `unclean`, `unknown`
   - Read latest checkpoint for `(tenant_id, environment)`
2. **Cursor recovery**
   - Start replay from `last_committed_event_seq + 1`
   - Require `run_id` (new), preserve prior `session_id` link in recovery metadata if resuming same logical session
3. **Journal replay**
   - Re-apply journal rows in deterministic sort: `(commit_ts, event_seq, journal_event_id)`
   - Apply idempotent merges only
4. **Integrity gates**
   - Gate A: no sequence gaps
   - Gate B: cash fold == snapshot balance
   - Gate C: position fold == snapshot positions
   - Gate D: external reconciliation pass (if external source available)
5. **Trading unlock**
   - New order writes allowed only after gates A/B/C pass; D may be time-bounded but must be recorded if deferred

## Mandatory fields in `restart_integrity_log`
- `restart_id` (UUID)
- `tenant_id`, `environment`
- `prior_run_id`, `new_run_id`
- `prior_session_id`, `effective_session_id`
- `process_epoch`
- `checkpoint_event_seq`
- `replay_start_seq`, `replay_end_seq`
- `gates_passed` (JSON)
- `unlock_ts`
- `status` (`blocked`,`degraded`,`unlocked`)

## Duplicate protection during replay
- Replays must use original idempotency keys.
- Any duplicate conflict resolved as idempotent success only when payload hash matches.
- Hash mismatch at same idempotency key escalates to `integrity_violation` and blocks unlock.

## Crash window handling
If crash occurs after journal commit but before snapshot update:
- replay recomputes snapshot from journal; snapshot row is treated as cache, not source of truth.

If crash occurs before journal commit acknowledgement:
- incoming event may be retried; dedupe rules prevent double insertion.

## Operator policy
- Never manually patch balances/positions in-place.
- Use correction events with `is_correction=true` and `supersedes_event_id`.
- Every blocked restart requires reconciliation artifact and explicit director/delegate sign-off event.
