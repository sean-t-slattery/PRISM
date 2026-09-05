# A1.1 — Point-in-time data and retention contract

**State:** specification complete; no eligible Kalshi research cohort exists
yet.
**Canonical schema:** [point_in_time_event_schema.json](contracts/point_in_time_event_schema.json)

## Purpose

This contract prevents PRISM from treating a final posterior, a dashboard
snapshot, or a resolution lookup as though it were the information available
at an earlier decision time. The canonical data product is an append-only
event ledger, not a reconstructed table of convenient columns.

## Event record requirements

Every market event is one JSONL record conforming to
`prism.pit.event.v1`. At minimum it carries:

| Field | Requirement | Why it matters |
|---|---|---|
| `record_id` | Globally unique, immutable identifier | Deduplication and audit reference |
| `source` / `raw_payload_ref` / `payload_sha256` | Exact origin, durable raw-payload location, and hash | Provenance and replay integrity |
| `market_ticker` / `event_type` / `source_sequence` | Venue identifier, type, and source ordering key | Deterministic reconstruction |
| `source_event_ts` | Timestamp assigned by the source | Orders events in the market's time domain |
| `arrival_ts` | Timestamp when PRISM first could observe the event | Enforces as-of availability |
| `ingested_at` | Timestamp when immutable storage accepted the record | Audits collection lag and retries |
| `event_payload` | Untouched normalized payload plus raw reference | Makes schema evolution explicit rather than destructive |
| resolution fields | Outcome, source, timestamp, ambiguity/exclusion reason | Separates eventual label acquisition from decision data |

The validator rejects records whose event time follows arrival time or whose
arrival follows ingestion. Clock-skew exceptions must be retained as explicit
quality incidents; they must never be silently reordered.

## Required cohort components

An A1 cohort is eligible only when all of the following are immutable and
hash-addressed:

1. `MARKET_EVENT_LEDGER` — trades, L1/L2 book changes, lifecycle events, and
   explicit gaps, with raw source payloads retained.
2. `EXECUTABLE_QUOTE_LEDGER` — bid, ask, depth, tick/price-level metadata, and
   source/arrival timestamps required to price a decision conservatively.
3. `RESOLUTION_LINKAGE` — market-to-outcome relation, source, resolution time,
   label-freeze time, and exclusion/ambiguity reasons.
4. `AS_OF_VIEW_MANIFEST` — exact partition hashes, cutoff, query/code revision,
   feature version, and decision window used by each model run.
5. `DATA_QUALITY_REPORT` — coverage, source lag, duplicates, gaps, stale or
   crossed quotes, missingness, clock skew, endpoint failures, and raw-count
   reconciliation by market and regime.

## Storage and retention rules

- Raw data is write-once under a source/date/partition path. Corrections create
  a new partition and supersession record; they never overwrite raw payloads.
- A manifest contains the SHA-256 of every partition and the schema version.
- Features and decision records contain only references to an `AS_OF_VIEW`
  manifest, never a mutable path without a content hash.
- A resolution may be appended after a market closes, but it is unavailable to
  all decision-time feature calculations until the charter's label-freeze rule.
- Collection must emit a `gap` event rather than impute a missing quote, trade,
  sequence number, fee, or timestamp.
- Existing old-stage CSVs, dashboard exports, synthetic fixtures, and outcome
  lookups are historical context unless they independently meet this contract.

## Verification commands

```bash
# Audit a legacy candidate without altering it; an ineligible result is the
# expected honest result for the current resolved-posterior file.
python3 scripts/alpha_rebuild/audit_a1_legacy_candidate.py \
  --out docs/project-plan/alpha-rebuild/A1_LEGACY_CANDIDATE_QUALITY_AUDIT.json

# After a canonical JSONL ledger exists, validate records in the test suite.
python3 -m unittest tests.test_alpha_rebuild_point_in_time
```

Passing a schema check is necessary but not sufficient for A1 exit: the
coverage and quality report must also satisfy a frozen cohort's acceptance
criteria and receive independent review.
