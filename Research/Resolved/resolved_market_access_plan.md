# Resolved Market Access Plan (P3-M2E Step 1)

## Scope
Define a safe, bounded live/historical retrieval split for settled/resolved markets and make overlap impossible under normal operation (with deterministic dedup fallback for race conditions).

## Endpoint Families Used
Single endpoint family for both tracks:
- `GET /trade-api/v2/markets`

Query families:
- **Live settled/resolved window**: `status=settled`, `min_close_ts=<cutoff_ts>`, `limit=<N>`, optional `cursor`
- **Historical settled/resolved window**: `status=settled`, `max_close_ts=<cutoff_ts-1>`, `limit=<N>`, optional `cursor`

Notes from bounded checks:
- `status=settled` is accepted and returns terminal records with `status=finalized` + `result`.
- `status=closed` is accepted, but for resolved-track consistency we standardize on `status=settled`.
- ISO-like close-time filters tested (`min_close_time`, `max_close_time`, etc.) did not show reliable filtering behavior in probes.
- `min_close_ts` / `max_close_ts` showed reliable boundary behavior and are selected for cutover.

## Cutoff Value / State (current probe)
Derived from bounded live sample (`/markets?status=settled&limit=200`):
- `cutoff_ts = 1773115133`
- `cutoff_iso_utc = 2026-03-10T03:58:53Z`

Boundary semantics observed:
- `max_close_ts` is inclusive
- `min_close_ts` is inclusive

Therefore, safe disjoint split is:
- **Live track**: `close_time_ts >= cutoff_ts` via `min_close_ts=cutoff_ts`
- **Historical track**: `close_time_ts <= cutoff_ts-1` via `max_close_ts=cutoff_ts-1`

Validation probe:
- Live query returned 200 records
- Historical query returned 200 records
- Ticker overlap: **0**

## Deduplication Strategy (live/historical overlap prevention)
Primary key:
- `ticker`

Canonical conflict policy (if same ticker ever appears in both feeds due to timing/race):
1. Keep row with latest `updated_time`
2. Prefer non-null `result`
3. Prefer terminal status ordering: `finalized > closed > open`
4. Preserve lineage (`source=live|historical`, first_seen, last_seen)

Operational rule:
- Split predicates are designed to be disjoint; dedup is a hard safety net, not the primary separator.

## Gate Conditions for Resolved-Track Data Eligibility
A market record is eligible for resolved-track ingestion only if all gates pass:
1. Retrieved from settled/closed terminal query family (standard: `status=settled`)
2. Record status is terminal (prefer `finalized`)
3. `result` exists and is valid (`yes` or `no`)
4. `close_time` parses to UTC timestamp
5. Split routing is unambiguous:
   - live stream route: `close_ts >= cutoff_ts`
   - historical stream route: `close_ts <= cutoff_ts-1`
6. Dedup canonicalization succeeds for ticker-level uniqueness

Reject conditions:
- Non-terminal status
- Missing/invalid `result`
- Missing/unparseable `close_time`
- Duplicate unresolved after tiebreak
- Persistent request failure past retry budget

## Failure Handling
- **429 Too Many Requests**: exponential backoff + jitter, capped retries, continue from persisted state
- **5xx/timeouts**: capped retries; on exhaustion, fail the segment and emit explicit checkpoint error
- **4xx bad_request**: treat as query contract drift; stop affected query family and alert
- **Payload/schema parse failure**: quarantine payload and continue bounded processing where safe

State persisted for restartability:
- active `cutoff_ts` (+ provenance query/time)
- last cursor per query family
- rejected ticker list with explicit reason

## Non-abusive bounded-check posture
This Step 1 analysis used bounded probes only (small `limit`, few page samples, no exhaustive crawl), and does not modify live-track artifacts.
