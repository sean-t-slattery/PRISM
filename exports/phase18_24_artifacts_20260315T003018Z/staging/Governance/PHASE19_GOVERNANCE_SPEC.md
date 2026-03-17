# PHASE19_GOVERNANCE_SPEC.md

## Phase 19 — Canonical Trading State Model, Journals, and Restart Integrity

### Objective
Define a restart-safe, idempotent, audit-grade state model for paper trading execution and accounting.

### Required state primitives (canonical)
Every Phase 19 artifact MUST support these primitives:

1. **Identity primitives**
   - `tenant_id` (string)
   - `environment` (enum: `paper`, `staging`)
   - `strategy_id` (string)
   - `market_id` (string)
   - `instrument_id` (string)

2. **Execution lineage primitives**
   - `run_id` (UUIDv7 recommended; required)
   - `session_id` (UUIDv7 recommended; required)
   - `process_epoch` (int64; increments each cold start)
   - `event_seq` (int64; per stream, strictly increasing)

3. **Idempotency and dedupe primitives**
   - `idempotency_key` (required for all write events)
   - `source_event_id` (external exchange/client event identity)
   - `dedupe_scope` (enum: `global`, `run`, `session`, `market`, `order`)
   - `dedupe_hash` (stable hash of business payload)

4. **Temporal primitives**
   - `event_ts` (UTC RFC3339 with milliseconds)
   - `ingest_ts` (UTC RFC3339 with milliseconds)
   - `commit_ts` (UTC RFC3339 with milliseconds)
   - `as_of_ts` (UTC RFC3339; snapshot valuation/reference time)

5. **Traceability primitives**
   - `actor_type` (enum: `director`, `delegate`, `system`)
   - `actor_id` (string)
   - `decision_id` (string; nullable for system-only events)
   - `correlation_id` (string)
   - `causation_id` (string)

6. **Consistency primitives**
   - `schema_version` (semver string)
   - `record_version` (optimistic lock counter)
   - `is_correction` (bool)
   - `supersedes_event_id` (nullable string)

### Mandatory governance requirements
1. Append-only journals for orders, fills, and ledger deltas.
2. Materialized snapshots for cash and positions must be rebuildable from journals.
3. All state transitions must be idempotent and replay-safe.
4. Restart policy must define recovery cursor and reconciliation gates.
5. Reconciliation must include internal consistency + broker/exchange parity checks.
6. Duplicate writes must be blocked by deterministic keys + unique constraints.

### Required deliverables
- PHASE19_STATE_MODEL_SPEC.md
- PHASE19_CASH_LEDGER_SCHEMA.md
- PHASE19_POSITION_BOOK_SCHEMA.md
- PHASE19_TRADE_AND_FILL_JOURNAL_SCHEMA.md
- PHASE19_RESTART_INTEGRITY_POLICY.md
- PHASE19_RECONCILIATION_SPEC.md
- PHASE19_DELEGATION_LEDGER.md

### Hard constraints
- Paper-only; no live capital deployment
- UTC-only timestamps in persisted state
- No silent mutation of historical journal rows (corrections only via superseding events)
