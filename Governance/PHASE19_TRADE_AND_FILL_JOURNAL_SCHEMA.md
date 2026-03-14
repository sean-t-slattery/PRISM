# PHASE19_TRADE_AND_FILL_JOURNAL_SCHEMA.md

## Table: `trade_fill_journal` (append-only)

| Field | Type | Required | Notes |
|---|---|---:|---|
| journal_event_id | UUID | Y | PK |
| tenant_id | TEXT | Y | primitive |
| environment | TEXT | Y | primitive |
| run_id | UUID | Y | execution lineage |
| session_id | UUID | Y | execution lineage |
| process_epoch | BIGINT | Y | start epoch |
| event_seq | BIGINT | Y | strict order within stream |
| idempotency_key | TEXT | Y | required write key |
| source_event_id | TEXT | N | exchange/client event id |
| dedupe_scope | TEXT | Y | `global`/`order`/`market` |
| dedupe_hash | TEXT | Y | canonical payload hash |
| event_ts | TIMESTAMPTZ | Y | UTC event time |
| ingest_ts | TIMESTAMPTZ | Y | UTC ingest time |
| commit_ts | TIMESTAMPTZ | Y | UTC commit time |
| actor_type | TEXT | Y | director/delegate/system |
| actor_id | TEXT | Y | who initiated |
| decision_id | TEXT | N | decision provenance |
| correlation_id | TEXT | Y | distributed trace ID |
| causation_id | TEXT | Y | parent event ID |
| strategy_id | TEXT | Y | strategy lineage |
| market_id | TEXT | Y | market |
| instrument_id | TEXT | Y | contract |
| order_id | TEXT | Y | client/internal order id |
| exchange_order_id | TEXT | N | venue order id |
| fill_id | TEXT | N | unique fill id |
| event_type | TEXT | Y | `ORDER_ACCEPTED`,`ORDER_REJECTED`,`PARTIAL_FILL`,`FILL`,`CANCEL`,`EXPIRE`,`CORRECTION` |
| side | TEXT | Y | `BUY`/`SELL` |
| qty | NUMERIC(20,8) | Y | event qty |
| price | NUMERIC(20,8) | N | nullable for reject/cancel |
| fee | NUMERIC(20,8) | N | fee at event |
| status_after | TEXT | Y | order status post event |
| is_correction | BOOLEAN | Y | default false |
| supersedes_event_id | UUID | N | correction chain |
| schema_version | TEXT | Y | semver |
| record_version | BIGINT | Y | optimistic lock counter |

## Unique/constraint policy
- PK: `journal_event_id`
- Unique idempotency: `(tenant_id, environment, dedupe_scope, idempotency_key)`
- Unique source event: `(tenant_id, environment, source_event_id)` where not null
- Unique order-fill pair: `(tenant_id, environment, order_id, fill_id)` where `fill_id IS NOT NULL`
- Unique payload fingerprint: `(tenant_id, environment, dedupe_scope, dedupe_hash)`
- Check: `event_ts <= ingest_ts <= commit_ts`
- Check: correction rows reference `supersedes_event_id`

## Duplicate-protection semantics
- Replayed transport message with same `idempotency_key` is a no-op success.
- Replayed exchange callback with same `source_event_id` is hard duplicate reject.
- New key with same payload fingerprint is treated as duplicate event and rejected.

## Fan-out contract
Each committed `FILL` / `PARTIAL_FILL` journal event must atomically enqueue:
1. cash ledger delta generation
2. position book delta generation
3. reconciliation watermark advance candidate

If fan-out fails, event remains committed but run state is marked `reconcile_required` before any new order placement.
