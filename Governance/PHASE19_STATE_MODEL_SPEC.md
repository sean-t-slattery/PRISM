# PHASE19_STATE_MODEL_SPEC.md

## Canonical entities

1. **Trade/Fill Journal (append-only facts)**
2. **Cash Ledger (append-only deltas + derived balance snapshot)**
3. **Position Book (position-lot deltas + derived position snapshot)**
4. **Run/Session Checkpoint State (restart cursors + reconciliation status)**

All entities implement required primitives from `PHASE19_GOVERNANCE_SPEC.md`.

## Global key policy
- Primary event key: `journal_event_id` (UUIDv7)
- Idempotency key uniqueness: `(tenant_id, environment, dedupe_scope, idempotency_key)`
- External duplicate guard: `(tenant_id, environment, source_event_id)` when present
- Payload duplicate guard: `(tenant_id, environment, dedupe_scope, dedupe_hash)`

## Write contract (restart-safe)
Each write must include:
- `run_id`, `session_id`, `process_epoch`
- `event_seq` (strictly increasing in stream)
- `event_ts`, `ingest_ts`, `commit_ts`
- `idempotency_key`

On conflict:
1. Same idempotency key + same payload hash => return existing row (idempotent success)
2. Same idempotency key + different payload hash => hard fail (`IDEMPOTENCY_KEY_REUSE_WITH_DIFFERENT_PAYLOAD`)
3. Same source_event_id already committed => hard fail (`DUPLICATE_SOURCE_EVENT`)

## Timestamp requirements
- Persist timestamps in UTC RFC3339 millisecond precision (e.g., `2026-03-14T15:55:12.384Z`)
- `event_ts <= ingest_ts <= commit_ts`
- `as_of_ts` required for any valuation snapshot rows

## Snapshot rebuild contract
- Cash snapshot = fold of cash ledger deltas ordered by `(commit_ts, event_seq, journal_event_id)`
- Position snapshot = fold of position deltas/fills ordered by `(commit_ts, event_seq, journal_event_id)`
- Rebuild must be deterministic for full replay and partial replay from checkpoint cursor

## Cross-entity invariants
1. Every fill event must create:
   - one trade/fill journal row
   - >=1 cash ledger delta row
   - >=1 position book delta row
2. Sum(cash deltas) over run/session range equals realized cash movement from fills + fees + funding adjustments
3. Net position quantity by instrument equals sum of signed fill quantities after corrections
4. Correction events must reference `supersedes_event_id` and never overwrite prior rows

## Checkpoint state
Required fields:
- `checkpoint_id`, `run_id`, `session_id`, `process_epoch`
- `last_committed_event_seq`
- `last_committed_journal_event_id`
- `last_reconciled_as_of_ts`
- `recovery_status` (`clean_shutdown`, `replay_required`, `reconcile_required`)
- `checkpoint_ts`

Restart entry condition:
- if `recovery_status != clean_shutdown`, replay from `last_committed_event_seq + 1` and run reconciliation gate before new order placement.
