# Kalshi Stage 2 — Market discovery + suitability scoring (notes)

These notes are meant to tighten **Stage 2** (market discovery + suitability scoring) using **only fields we can reliably observe from `GET /markets`** in our current codebase, and to prepare Stage 3 live ingestion without crossing into trading.

## 0) What `/markets` fields we actually use today (code reality)

The current discovery workflow (`src/prism_director/market_discovery/workflow.py`) pulls `/markets` pages and then normalizes a small set of fields via best-effort key mapping:

- Identifiers
  - `market_id` \| `id` \| `ticker`
  - `event_ticker` \| `event` \| `series_ticker`
- Market metadata
  - `title` \| `name`
  - `category` \| `event_type`
  - `status`
  - `open_time` \| `open_ts`
  - `close_time` \| `close_ts` \| `expiration_ts` \| `expiration_time`
- Activity / liquidity proxies
  - `liquidity` \| `liquidity_score` \| `liquidity_dollars`
  - `volume_24h` \| `volume` \| `trade_volume` \| `open_interest` \| `open_interest_fp`
- Pricing
  - `bid` \| `yes_bid` \| `best_bid`
  - `ask` \| `yes_ask` \| `best_ask`
  - `last_price` \| `last` \| `price`

Implication: any improvements should be expressible with some combination of the above keys **or** explicitly call out that we need to start capturing an additional key from `/markets` (still read-only).

## 1) Suggested improvements to discovery filters (still `/markets`-only)

### 1.1 Add hard “data quality” checks (schema drift / bad pages)
**Problem:** `/markets` can return pages with missing bid/ask/last or inconsistent types; today we silently drop a lot and may end up with <5 candidates.

**Improvements:**
- **Record field presence rates per page** (e.g., % with `yes_bid` present) and persist a small `schema_stats.json` summary in the run directory.
- Fail early (with actionable message) if key fields are missing globally (e.g., <20% of open markets have `bid`/`ask`). That’s usually a base URL/version mismatch.

Suggested per-page stats (computed from raw market dicts):
- fraction with any ID field
- fraction with `status`
- fraction with any close/expiration field
- fraction with bid+ask
- fraction with last price
- fraction with any volume/open_interest

### 1.2 Prefer **explicit “open” status**, but allow “active” only if observed
Current code allows `status in {open, active}`.

**Improvement:** keep allowlist, but also:
- Emit a `status_histogram` in the report so we can see whether the API uses `open`, `active`, `trading`, etc.
- If an unknown status dominates, warn that the allowlist may be wrong for the chosen base URL.

### 1.3 Replace a single volume threshold with a **two-pass filter: activity + tradability**
Today: a single `volume_threshold` gates everything; if it fails we adaptively lower.

**Improvement (still only `/markets` fields):**
1) **Activity pass:** require `volume_24h` if present; else fall back to `open_interest`.
2) **Tradability pass:** require sane pricing + spread.

Add a small `volume_source` label per market:
- `"volume_source": "volume_24h" | "volume" | "trade_volume" | "open_interest" | "open_interest_fp" | "missing"`

This makes it audit-friendly when we later compare research performance.

### 1.4 Tighten the price sanity checks to avoid unit confusion
We currently treat values in (1,100] as “cents” and divide by 100.

**Improvements:**
- Apply the cents-normalization consistently to **bid/ask/last** and also compute and persist:
  - `price_unit_guess`: `"prob" | "cents" | "unknown"`
  - `mid = (bid+ask)/2`
- Reject markets where normalization would be ambiguous (e.g., bid=0.6 ask=62).

### 1.5 Add a “pinned market” exclusion based on **bid/ask**, not last
Price-extremes penalty currently uses `last_price` only.

**Improvement:**
- If bid/ask both near 0 or both near 1, the market is effectively pinned even if last is stale.
- Define `pinned_score` using `mid` (preferred) else last:
  - pinned if `mid < 0.03` or `mid > 0.97` (tunable)

### 1.6 Add an “expiry window” filter band (not just minimum)
We currently require `close_time >= now + min_hours_to_close`.

**Improvements:**
- Add an **upper bound** (e.g., `max_days_to_close`) to avoid extremely long-dated markets during early PRISM validation.
- Record `time_to_expiry_hours` as a numeric field in scored outputs for analysis.

## 2) Suggested improvements to suitability scoring dimensions (using existing fields)

The current `PRISM_RESEARCH_SCORE` is a weighted sum of liquidity, spread, volume, time-to-expiry, and “price variability”. Below are upgrades that don’t require new endpoints.

### 2.1 Spread scoring: use **relative spread** where possible
Absolute spread in probability space is fine, but it penalizes near-0/near-1 markets weirdly.

Add an optional relative metric:
- `rel_spread = (ask-bid) / max(1e-6, min(mid, 1-mid))`
- Score using a cap (e.g., rel_spread <= 0.25 is good).

Keep absolute spread as a guardrail; use relative spread to rank within the guardrails.

### 2.2 Replace “liquidity” saturating at 1000 with a **log/sqrt** curve
Liquidity values may be heavy-tailed.

Suggestion:
- `liquidity_score = clamp01(log1p(liq)/log1p(L_sat))` (choose `L_sat` ~ 5k or 10k after observing data)

### 2.3 Volume scoring: explicitly separate “recent flow” vs “standing interest”
If `volume_24h` is present, it’s a better proxy for near-term informativeness than `open_interest`.

Suggestion:
- `flow_score` from `volume_24h` if available
- `interest_score` from `open_interest`
- overall activity score: `0.7*flow + 0.3*interest` (or use whichever exists)

Persist which components were used.

### 2.4 Add a “market completeness” score to reduce brittle picks
If a market barely passes filters but has many missing fields, it’s more likely to break downstream ingestion.

Define:
- `field_coverage = (# of required normalized fields present) / (required_count)`
- include a small weight (e.g., 5–10%) or use as a tie-breaker.

Required fields candidate set:
- `market_id`, `title`, `event_ticker`, `close_time`, `status`, `bid`, `ask`, `last_price`, `volume`/`open_interest`, `liquidity`

### 2.5 Add a category/event-type allowlist (optional but practical)
Because we only have `category`/`event_type` (best-effort), keep this **configurable**:
- `event_type_allowlist` (already supported conceptually in `KalshiRestClient.discover_markets`)
- Emit distribution of categories in the discovery report.

Rationale: early PRISM validation should focus on categories with stable resolution sources and frequent trading.

## 3) Suggested improvements that require *capturing more `/markets` fields* (still read-only)

These are incremental: we still call `GET /markets`, but we should **persist a few additional keys** if present. This helps research later without needing extra API calls.

### 3.1 Capture “rules / resolution source” style fields (if present)
Many prediction market APIs include some version of:
- `rules`, `resolution`, `settlement`, `source`, `description`, `subtitle`

Action:
- In normalization, add a small set of optional text fields:
  - `subtitle`, `description`, `rules_primary`, `rules_secondary`, `resolution_source`
- Do **not** use them for scoring yet; just persist.

Why: Stage 2 suitability should eventually exclude markets with ambiguous settlement criteria.

### 3.2 Capture contract structure fields (if present)
If `/markets` includes things like:
- `market_type` (binary vs range ladder)
- `strike_type` / `floor` / `cap` / `bucket`

Persist them. Later scoring can prefer binary markets initially.

### 3.3 Capture `created_time` and/or `updated_time` (if present)
We already try `open_time`; but for staleness debugging, `updated_time` is gold.

Persist:
- `created_time` (ISO)
- `updated_time` / `last_updated_time`

Use later to detect stale listings vs fresh books.

## 4) Stage 3 prep: discovery outputs needed for live ingestion (handoff contract)

Discovery should emit enough structured data that Stage 3 can pick up without re-calling `/markets`:

Minimum handoff per selected market:
- `market_id`
- `event_ticker`
- `title`
- `close_time` (parsed + original)
- pricing snapshot (`bid`, `ask`, `last_price`, `spread`, `mid`, `price_unit_guess`)
- activity snapshot (`volume`, `volume_source`, `liquidity`)
- scoring breakdown + final score
- `field_coverage`

If we add these fields to `selected_markets.json` now, Stage 3 can be purely “ingest orderbook + trades for selected IDs” and keep the coupling small.

## 5) Proposal: additional artifacts for PRISM-research (redacted summaries only)

Research will need consistent, minimal, non-sensitive artifacts to evaluate discovery quality across runs.

Emit in `runs/<run_id>/market_discovery/`:

1) `schema_stats.json` (no raw secrets)
- counts and presence rates for key fields
- status/category histograms
- observed key name variants (e.g., saw `expiration_time` vs `close_time`)

2) `market_scores.csv` (already exists)
- add columns: `mid`, `price_unit_guess`, `volume_source`, `field_coverage`, `time_to_expiry_hours`

3) `selected_markets.json` (already exists)
- ensure it contains the *full scored row* per selected market (it currently does)
- include a `selection_rationale` section:
  - thresholds used
  - top-N selection method

4) `DISCOVERY_REPORT.md` (already exists)
- add a “Schema / field health” section summarizing `schema_stats.json`

All of the above can be safely redacted via `src.prism_director.boundary.router.redact` (already used) and contains no credentials.
