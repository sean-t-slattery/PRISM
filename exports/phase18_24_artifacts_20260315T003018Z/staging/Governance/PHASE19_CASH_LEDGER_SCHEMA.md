# PHASE19_CASH_LEDGER_SCHEMA.md

## Table: `cash_ledger_events` (append-only)

| Field | Type | Required | Notes |
|---|---|---:|---|
| journal_event_id | UUID | Y | PK |
| tenant_id | TEXT | Y | primitive |
| environment | TEXT | Y | `paper`/`staging` |
| run_id | UUID | Y | primitive |
| session_id | UUID | Y | primitive |
| process_epoch | BIGINT | Y | primitive |
| event_seq | BIGINT | Y | monotonic stream seq |
| idempotency_key | TEXT | Y | dedupe primitive |
| source_event_id | TEXT | N | external event ID |
| dedupe_scope | TEXT | Y | recommended `order` or `global` |
| dedupe_hash | TEXT | Y | stable payload hash |
| event_ts | TIMESTAMPTZ | Y | UTC |
| ingest_ts | TIMESTAMPTZ | Y | UTC |
| commit_ts | TIMESTAMPTZ | Y | UTC |
| as_of_ts | TIMESTAMPTZ | Y | valuation/reference time |
| actor_type | TEXT | Y | director/delegate/system |
| actor_id | TEXT | Y | actor identity |
| correlation_id | TEXT | Y | trace |
| causation_id | TEXT | Y | trace |
| market_id | TEXT | N | optional for fees/funding |
| instrument_id | TEXT | N | optional |
| order_id | TEXT | N | optional |
| fill_id | TEXT | N | optional |
| entry_type | TEXT | Y | `fill_cash`, `fee`, `rebate`, `funding`, `correction` |
| currency | TEXT | Y | ISO code, expected `USD` |
| amount_delta | NUMERIC(20,8) | Y | signed cash movement |
| balance_after | NUMERIC(20,8) | N | materialized convenience |
| is_correction | BOOLEAN | Y | default false |
| supersedes_event_id | UUID | N | required if correction |
| schema_version | TEXT | Y | semver |
| record_version | BIGINT | Y | optimistic lock counter |

## Unique/constraint policy
- PK: `journal_event_id`
- Unique: `(tenant_id, environment, dedupe_scope, idempotency_key)`
- Unique (nullable-aware): `(tenant_id, environment, source_event_id)` where `source_event_id IS NOT NULL`
- Unique: `(tenant_id, environment, dedupe_scope, dedupe_hash)`
- Check: `event_ts <= ingest_ts AND ingest_ts <= commit_ts`
- Check: `is_correction = true` implies `supersedes_event_id IS NOT NULL`

## Duplicate-protection rules
1. Duplicate fill replay cannot double-debit cash because same `idempotency_key` resolves idempotently.
2. Exchange resend with same `source_event_id` is blocked.
3. Payload-level duplicate with regenerated key is blocked by `dedupe_hash`.

## Snapshot: `cash_balance_snapshot`
- keyed by `(tenant_id, environment, currency)`
- fields: `available_balance`, `restricted_balance`, `total_balance`, `as_of_ts`, `last_event_seq`, `last_journal_event_id`, `run_id`, `session_id`
- rebuild source: ordered fold of `cash_ledger_events`
