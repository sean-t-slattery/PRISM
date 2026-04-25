# LIVE_KALSHI_PRISM_TEST (isolated live Kalshi workflow)

This repo includes a **mock-first** live workflow harness that validates PRISM’s *streaming update* plumbing and—critically—enforces **strict isolation** between verticals:

- **PRISM-research**: offline experiments/theory/calibration (must not call Kalshi APIs)
- **PRISM-kalshi**: live connectors/ingestion/live evaluation
- **prism-director**: the **only** allowed bridge (router + schema validation + redaction + rate/size limits)

## Current status / truth surface
For the current active objective, caveats, and next tasks, start with [`docs/project-plan/STATUS_BOARD.md`](project-plan/STATUS_BOARD.md).
For exact command-to-artifact verification rows, use [`docs/project-plan/VERIFICATION_MATRIX.md`](project-plan/VERIFICATION_MATRIX.md).
Those files are the active current-truth layer and are not live-authorization signals.

As of the 2026-04-24 truth-hardening slice, that current-truth layer records:
- fresh PASS results for the full four-command Phase 19 state-hardening bundle,
- a freshly rerun authenticated production read-only proof via `scripts/kalshi/run_prod_read_only_verification.py`, and
- a passing write-path authority audit after routing the legacy demo-write wrapper through the sanctioned PRISM-driven runner.

## Run (mock-first)

From repo root:

```bash
python3 scripts/run_live_kalshi_prism_test.py --markets DEMO1,DEMO2 --mock --batch-size 1 --max-batches 10
```

## Run (live, read-only)

Live mode is **read-only** (market discovery + market data streaming only). It is **opt-in**.

For current authenticated read-only provenance, the bounded proof command is:

```bash
python3 scripts/kalshi/run_prod_read_only_verification.py
```

That proof is narrower than the full workflow harness: it verifies authenticated production read-only account/market access and writes auditable artifacts under `runs/kalshi-prod-readonly-<timestamp>/kalshi_prod_read_only/`.

Environment variables (no secrets committed):

```bash
export KALSHI_BASE_URL="https://trading-api.kalshi.com"   # optional
export KALSHI_KEY_ID="..."                               # optional placeholder
export KALSHI_KEY_SECRET="..."                           # optional placeholder
export KALSHI_TIMEOUT_S="10"                             # optional
```

Then run:

```bash
python3 scripts/run_live_kalshi_prism_test.py --live --markets <MARKET_ID_1>,<MARKET_ID_2> --max-runtime-s 60
```

Notes:
- Current implementation uses a **REST polling fallback** (websocket drop-in later).
- The workflow still writes the same artifacts and enforces the same schemas.

Artifacts are written to:

```
runs/<run_id>/live_kalshi/
  summary.json
  metrics_aggregated.csv
  incidents.jsonl
  markets/<market_id>/posterior_timeseries.csv
  markets/<market_id>/diagnostics.json
```

## Configuration knobs

The canonical workflow registry is:

- `src/prism_director/workflows/registry.py`

Key knobs under `LIVE_KALSHI_PRISM_TEST.knobs`:

- `market_filters`: series/tickers/event type allow-list, min volume, max spread
- `streaming`: batch size and update cadence
- `pause_thresholds`: stale feed seconds, max error rate
- `artifact_pins`: frozen artifact ids for priors/params/calibration mappings

## Isolation and safety model

Isolation is enforced by the director router in:

- `src/prism_director/boundary/router.py`

Mechanisms:

- explicit allow-list of `(source_vertical, dest_vertical, message_type)`
- schema validation for each message type (`src/prism_director/boundary/schemas.py`)
- payload size limits (defense-in-depth)
- redaction: keys matching `token|api_key|secret|cookie` are replaced with `[REDACTED]`

### Allowed flows

- PRISM-kalshi → prism-director ✅ (storage / dashboards)
- PRISM-kalshi → prism-director → PRISM-research ✅ **ONLY** redacted summaries (`RedactedDiagnosticsSummary`)
- PRISM-research → prism-director → PRISM-kalshi ✅ **ONLY** frozen artifact references (`FrozenArtifact`)

### Disallowed

- PRISM-kalshi ↔ PRISM-research direct ❌
- raw trades/orderbook routed into PRISM-research ❌

## Adding real Kalshi connectivity

Implement `KalshiConnectorAgent` to authenticate and stream events **without committing secrets**.

- Load API keys/tokens from environment variables or a secret store.
- Emit *append-only* incremental event batches (`MarketEventBatch`), and avoid “reload full market” loops.
