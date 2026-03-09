# ARTIFACT_SCHEMA (Discovery + Live Test Artifacts + Redaction)

**Status:** DRAFT

This document defines the **minimum required artifacts**, their expected fields, and the **redaction rules** for PRISM market discovery and live workflow test runs.

---

## 1) Redaction rules (binding)
Redaction is applied recursively by `src/prism_director/boundary/router.py:redact`.

### 1.1 Key-based secret redaction
If an object key matches:

- `/token|api[_-]?key|secret|cookie/i`

then the value MUST be replaced with the literal string:

- `"[REDACTED]"`

### 1.2 Where redaction must be applied
- Before routing validation (defense-in-depth)
- Before writing any artifact JSON/JSONL
- On `config_snapshot` always

### 1.3 What redaction does *not* permit
- Do not transmit secrets with the expectation that they will be redacted.
- Secrets should never be emitted in the first place.

---

## 2) Live workflow run artifacts (`LIVE_KALSHI_PRISM_TEST`)
Writer: `src/prism_director/live_kalshi/artifacts.py:RunArtifactWriter`

### 2.1 Directory layout
```
runs/<run_id>/live_kalshi/
  summary.json
  metrics_aggregated.csv
  incidents.jsonl
  markets/<market_id>/
    posterior_timeseries.csv
    diagnostics.json
```

### 2.2 `summary.json` (required)
**Type:** JSON object

**Required keys** (minimum contract):
- `workflow` (string)
- `run_id` (string)
- `git_commit` (string; may be `UNKNOWN`)
- `created_at` (string; ISO-8601 Z)
- `schema_versions` (object; copy of `SCHEMA_VERSIONS`)
- `config_snapshot` (object; redacted)
- `n_markets` (int)
- `markets` (array of strings)

### 2.3 `markets/<market_id>/posterior_timeseries.csv` (required)
**Type:** CSV

**Minimum columns** (may include extras):
- `t` (number; unix seconds or monotone tick)
- `alpha` (number)
- `beta` (number)
- `mean` (number)
- `var` (number)

### 2.4 `markets/<market_id>/diagnostics.json` (required)
**Type:** JSON object

**Minimum keys** (inherits run meta plus per-market):
- all `summary.json` meta keys (`workflow`, `run_id`, `git_commit`, `created_at`, `schema_versions`, `config_snapshot`)
- `market_id` (string)

All diagnostic payloads MUST be redacted.

### 2.5 `metrics_aggregated.csv` (required)
**Type:** CSV

**Minimum columns**:
- `market_id` (string)
- `t` (number)
- `latency_ms` (number)
- `score_proxy` (number)

### 2.6 `incidents.jsonl` (required)
**Type:** JSON Lines (one object per line)

**Minimum keys per line**:
- run meta keys (same as `summary.json` meta)
- incident-specific fields (free-form) MUST be redacted

---

## 3) Market discovery artifacts (`KALSHI_MARKET_DISCOVERY_AND_SELECTION`)
Implementation: `src/prism_director/market_discovery/workflow.py`

### 3.1 Directory layout
```
runs/<run_id>/market_discovery/
  raw_markets.json
  filtered_markets.json
  market_scores.csv
  selected_markets.json
  DISCOVERY_REPORT.md
```

### 3.2 `raw_markets.json` (required)
**Purpose:** captured raw market listings (read-only) for reproducibility.

**Minimum keys**:
- `pages` (int)
- `markets` (array of objects)

All objects MUST be redacted.

### 3.3 `filtered_markets.json` (required)
**Minimum keys**:
- `used_volume_threshold` (number)
- `markets` (array of normalized market objects)

Normalized market object keys (best-effort; may be null):
- `market_id`, `title`, `category`, `event_ticker`, `open_time`, `close_time`, `liquidity`, `volume`, `bid`, `ask`, `last_price`, `status`

### 3.4 `market_scores.csv` (required)
**Minimum columns**:
- identifiers: `market_id`, `event_ticker`, `title`, `category`, `close_time`
- liquidity/price: `liquidity`, `volume`, `bid`, `ask`, `last_price`, `spread`
- component scores: `liquidity_score`, `spread_score`, `volume_score`, `time_to_expiry_score`, `price_variability_score`
- `PRISM_RESEARCH_SCORE`

### 3.5 `selected_markets.json` (required)
**Minimum keys**:
- `run_id` (string)
- `selected_market_ids` (array of strings)
- `selected` (array of selected normalized+scored market objects; redacted)

### 3.6 `DISCOVERY_REPORT.md` (required)
A human-readable summary that must include:
- run id + created timestamp
- thresholds requested and used
- explanation of scoring weights
- top-ranked selected markets table

---

## 4) Boundary message schemas (director router)
Authoritative implementation: `src/prism_director/boundary/schemas.py`

This document does not re-specify every field, but these **constraints matter for artifacts**:

- `RedactedDiagnosticsSummary` is the only live → research payload.
- `FrozenArtifact` is the only research → live payload.
- All payloads are limited in size and must be JSON-serializable.

---

## 5) Audit checklist (minimum)
A run is **artifact-complete** if:
- all required files exist per layout
- JSON/JSONL files parse successfully
- no unredacted secret keys appear (per redaction regex)
- `run_id` matches directory name
- `created_at` is present and UTC Z
