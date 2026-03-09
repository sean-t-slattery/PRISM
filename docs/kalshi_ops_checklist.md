# Kalshi ops checklist — discovery + safe live ingestion test

This is an operational checklist for running **Stage 2 market discovery** and a **Stage 3 live ingestion smoke test** safely.

Constraints assumed:
- **Read-only** API usage (no trading endpoints).
- No leaking secrets in logs.
- Audit-friendly: deterministic artifacts, bounded API calls, clear failure modes.

---

## A) Preflight (before any API calls)

### A1. Environment sanity
- [ ] Confirm base URL (avoid wrong API version/domain):
  - `KALSHI_BASE_URL` (default in code: `https://api.elections.kalshi.com/trade-api/v2`)
  - If using a different host/version, expect schema differences; be ready to inspect `raw_markets.json`.
- [ ] Confirm auth material is present (without printing it):
  - Either `KALSHI_BEARER_TOKEN`, or `KALSHI_KEY_ID` + (`KALSHI_KEY_SECRET` OR `KALSHI_PRIVATE_KEY_PATH`).
  - Ensure `KALSHI_PRIVATE_KEY_PATH` exists and is readable if used.
- [ ] Keep debug logging off unless actively diagnosing:
  - `KALSHI_DEBUG=0` (default). If `1`, it must never print headers/secrets (client already avoids this).

### A2. Rate-limit posture / retries
KalshiRestClient behavior:
- Retries on 429/5xx with exponential backoff.

Operational settings:
- [ ] Ensure `KALSHI_TIMEOUT_S` is reasonable (default 10s).
- [ ] Keep `max_retries` small in live tests (default 4) to avoid long hangs.
- [ ] Plan a **request budget** per run (see Section D).

### A3. Output directories + run IDs
- [ ] Choose a unique `run_id` (timestamp + short tag).
- [ ] Verify write permissions under `runs/<run_id>/...`.
- [ ] Ensure artifacts are treated as potentially sensitive market data (but not credentials).

---

## B) Stage 2 — Market discovery run (bounded, reproducible)

Target implementation: `src/prism_director/market_discovery/workflow.py`.

### B1. Run configuration guardrails
- [ ] Set `max_markets` small for initial experiments (e.g., 5–10).
- [ ] Keep a minimum time-to-close window (default `min_hours_to_close=48`).
- [ ] Keep a reasonable `max_spread` (default 0.25 in probability units).
- [ ] Use the configured markets path (default `markets_endpoint_path=/markets`).

### B2. Pagination safety
The workflow already includes safety stops:
- stops when `cursor` is missing
- OR `page >= 25`
- OR `len(all_markets) >= 2500`

Operational checklist:
- [ ] If you hit page/market caps frequently, add a server-side filter (if supported) such as `limit` or `series_ticker` (only if known safe).
- [ ] If pagination never ends (cursor loops), stop and investigate response shape; do not raise caps blindly.

### B3. Artifact verification (post-run)
Confirm these files exist:
- [ ] `runs/<run_id>/market_discovery/raw_markets.json`
- [ ] `.../filtered_markets.json`
- [ ] `.../market_scores.csv`
- [ ] `.../selected_markets.json`
- [ ] `.../DISCOVERY_REPORT.md`

Sanity checks:
- [ ] `selected_market_ids` count >= 5 (workflow enforces this).
- [ ] `market_scores.csv` has numeric bid/ask/last in [0,1].
- [ ] Confirm close times are in the future and > min_hours_to_close.

### B4. Staleness / schema drift quick check
- [ ] Open `raw_markets.json` (redacted) and confirm keys match expectations (`markets` array present).
- [ ] If most markets lack bid/ask/last, you may be hitting an endpoint variant that does not include quotes; adjust scoring to use orderbook for pricing only after Stage 3 is ready.

---

## C) Stage 3 — Live ingestion smoke test (read-only)

Goal: verify we can safely ingest *some* live data (orderbook + trades) for the selected markets.

Endpoints used by the current REST client:
- `GET /markets/{market_id}/orderbook`
- `GET /markets/{market_id}/trades?since=<unix>&limit=<n>`

### C1. Safety constraints for smoke test
- [ ] Test with **1–2 markets** first.
- [ ] Use a short wall-clock window (e.g., 5–15 minutes).
- [ ] Enforce a maximum request rate (see Section D).
- [ ] No account endpoints; no order placement.

### C2. Orderbook ingestion checks
- [ ] Record snapshot time (local UTC ISO string) per fetch.
- [ ] Validate response shape before saving:
  - existence of `orderbook.yes` / `orderbook.no` arrays (or whatever keys appear)
  - price levels monotonic (best-effort validation only)
- [ ] Compute and log a tiny summary per snapshot:
  - best yes bid/ask (if present)
  - top-of-book size
  - depth count

### C3. Trades ingestion checks
- [ ] Start with `since = now - 3600` (1h) to limit volume.
- [ ] Respect pagination/cursors if the endpoint returns them; if not supported, cap via `limit`.
- [ ] Deduplicate by `trade_id` if present.
- [ ] Persist the max observed trade timestamp and resume from that (`since = max_ts_seen`).

### C4. Staleness detection
- [ ] If the orderbook snapshot doesn’t change for N polls, flag as possibly stale or halted.
- [ ] If trades endpoint returns empty repeatedly while `/markets` shows high volume, flag mismatch.

### C5. Failure handling (don’t thrash the API)
- [ ] On 429: allow client backoff; also increase poll interval.
- [ ] On repeated 5xx: stop test; capture last error and last successful artifact.
- [ ] On schema mismatch: store raw response sample (redacted) and stop.

---

## D) Request budgeting (practical rate-limit hygiene)

Because public rate limits can vary, use a conservative budget unless you have explicit limits.

Recommended safe defaults for smoke tests:
- Discovery `/markets`:
  - max 25 pages (already enforced)
  - add 100–200ms courtesy sleep between pages if needed (archive scripts used 100ms)
- Live polling:
  - orderbook: **1 request / 10–30s per market**
  - trades: **1 request / 30–60s per market**

Hard stop triggers:
- > 10 consecutive minutes of 429s
- > 20 total retries in a 5-minute window
- any sign we are looping cursors or repeatedly re-downloading identical pages

---

## E) Artifacts to emit for research (redacted summaries)

During live smoke tests, emit only what research needs and keep it minimal.

Suggested per-run directory: `runs/<run_id>/kalshi_live_smoke/`

- `LIVE_SMOKE_REPORT.md`
  - markets tested
  - wall-clock duration
  - request counts by endpoint
  - errors encountered
- `orderbook_samples.jsonl`
  - one JSON object per snapshot: `{ts_utc, market_id, best_bid, best_ask, depth_yes, depth_no, raw_redacted}`
- `trade_samples.jsonl`
  - one JSON object per poll: `{ts_utc, market_id, n_trades, max_trade_ts, raw_redacted}`
- `staleness_metrics.json`
  - per market: last-change time, unchanged-streak counts

Redaction:
- [ ] Apply existing redaction utilities where available; never store headers or tokens.

---

## F) Go/No-Go criteria for expanding live ingestion

Proceed to broader live ingestion only if:
- [ ] Discovery yields >= 5 candidates consistently across multiple runs.
- [ ] For at least one market, orderbook snapshots update over time (not frozen).
- [ ] Trades polling produces stable pagination and deduping is straightforward.
- [ ] Error rate is low (few retries, no prolonged 429s).

Otherwise, keep scope small and focus on schema stabilization + artifact quality.
