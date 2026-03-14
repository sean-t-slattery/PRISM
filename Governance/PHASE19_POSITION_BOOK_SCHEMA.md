# PHASE19_POSITION_BOOK_SCHEMA.md

## Table: `position_book_events` (append-only)

| Field | Type | Required | Notes |
|---|---|---:|---|
| journal_event_id | UUID | Y | PK |
| tenant_id | TEXT | Y | primitive |
| environment | TEXT | Y | primitive |
| run_id | UUID | Y | primitive |
| session_id | UUID | Y | primitive |
| process_epoch | BIGINT | Y | primitive |
| event_seq | BIGINT | Y | monotonic stream seq |
| idempotency_key | TEXT | Y | dedupe primitive |
| source_event_id | TEXT | N | external ID |
| dedupe_scope | TEXT | Y | typically `order` or `market` |
| dedupe_hash | TEXT | Y | stable hash |
| event_ts | TIMESTAMPTZ | Y | UTC |
| ingest_ts | TIMESTAMPTZ | Y | UTC |
| commit_ts | TIMESTAMPTZ | Y | UTC |
| as_of_ts | TIMESTAMPTZ | Y | valuation/reference |
| actor_type | TEXT | Y | director/delegate/system |
| actor_id | TEXT | Y | actor identity |
| correlation_id | TEXT | Y | trace |
| causation_id | TEXT | Y | trace |
| strategy_id | TEXT | Y | strategy lineage |
| market_id | TEXT | Y | market lineage |
| instrument_id | TEXT | Y | contract/instrument |
| side | TEXT | Y | `YES`/`NO` (or `LONG`/`SHORT`) |
| quantity_delta | NUMERIC(20,8) | Y | signed |
| open_lots_delta | JSONB | N | lot additions/removals |
| avg_cost_after | NUMERIC(20,8) | N | derived convenience |
| net_qty_after | NUMERIC(20,8) | N | derived convenience |
| is_correction | BOOLEAN | Y | default false |
| supersedes_event_id | UUID | N | correction link |
| schema_version | TEXT | Y | semver |
| record_version | BIGINT | Y | optimistic lock counter |

## Unique/constraint policy
- PK: `journal_event_id`
- Unique: `(tenant_id, environment, dedupe_scope, idempotency_key)`
- Unique where source exists: `(tenant_id, environment, source_event_id)`
- Unique: `(tenant_id, environment, dedupe_scope, dedupe_hash)`
- Check: `event_ts <= ingest_ts <= commit_ts`
- Check: correction rows must provide `supersedes_event_id`

## Position snapshot table: `position_book_snapshot`
Key: `(tenant_id, environment, strategy_id, market_id, instrument_id, side)`

Required fields:
- `net_quantity`
- `avg_cost`
- `realized_pnl`
- `unrealized_pnl`
- `mark_price`
- `as_of_ts`
- `last_event_seq`
- `last_journal_event_id`
- `run_id`, `session_id`

## Restart-safe rules
- Snapshot updates only after journal commit.
- Recovery replay recalculates snapshots from `last_reconciled_as_of_ts` cursor.
- If replay detects gap in `event_seq`, set system state to `reconcile_required` and block new orders.
