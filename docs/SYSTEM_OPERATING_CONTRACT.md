# SYSTEM_OPERATING_CONTRACT (PRISM Director / Isolation + Evidence Discipline)

**Status:** DRAFT (audit-friendly; intended to become AUTHORITATIVE once reviewed)

## 0) Purpose
Define the **non-negotiable operating rules** for the PRISM multi-vertical system used in live Kalshi workflows:

- strict isolation between verticals
- approved cross-vertical message types (schema + size limits)
- redaction and “no secrets in artifacts” discipline
- what constitutes **valid evidence** for live tests

This contract constrains **agents, humans, and code equally**.

---

## 1) System boundaries (verticals)

### 1.1 PRISM-research (offline)
- May run theory, calibration, and offline evaluation.
- **Must not call Kalshi APIs** and must not ingest raw live feeds.
- May emit **references** to frozen artifacts (not raw parameter blobs) intended for live workflows.

### 1.2 PRISM-kalshi (live connectors)
- May connect to Kalshi (read-only) for discovery + streaming market data.
- Must treat all inbound/outbound as **untrusted** and never exfiltrate secrets.

### 1.3 prism-director (only bridge)
- The **only** permitted bridge between PRISM-research and PRISM-kalshi.
- Enforces:
  - explicit allow-list routing (source, destination, message_type)
  - schema validation
  - payload size caps
  - recursive redaction
  - artifact writing (append-only run directories)

---

## 2) Routing / isolation rules (binding)

### 2.1 Hard rule
> **PRISM-kalshi and PRISM-research MUST NOT communicate directly.**

All cross-vertical exchange MUST flow through `src/prism_director/boundary/router.py`.

### 2.2 Allowed routes (canonical)
Workflow routers are defined in `src/prism_director/workflows/registry.py`.

For the live workflow (`LIVE_KALSHI_PRISM_TEST`), the intended allowed flows are:

- **PRISM-kalshi → prism-director**: operational + storage + dashboard messages
  - `MarketEventBatch`, `ActiveMarketSet`, `EvidenceUpdate`, `PosteriorState`, `LiveMetrics`, `RedactedDiagnosticsSummary`
- **PRISM-kalshi → PRISM-research**: **redacted summaries only**
  - `RedactedDiagnosticsSummary`
- **PRISM-research → PRISM-kalshi**: **frozen artifact references only**
  - `FrozenArtifact`
- **PRISM-research → prism-director**: advisory + registry
  - `ResearchAdvisory`, `FrozenArtifact`

Any other route is **forbidden**.

### 2.3 Schema validation and size limits
- Every routed payload MUST validate against `src/prism_director/boundary/schemas.py`.
- Payloads MUST be JSON-serializable.
- Payload size MUST be ≤ `RouterConfig.max_payload_bytes` (default: 256 KB).

### 2.4 Redaction (defense-in-depth)
- The router applies recursive redaction before validation and before artifact writes.
- Keys matching `/token|api[_-]?key|secret|cookie/i` are replaced with `"[REDACTED]"`.
- Redaction is not a license to transmit secrets; it is a last-resort safety layer.

---

## 3) Evidence discipline (what research is allowed to “see”)

### 3.1 Research-visible live evidence
PRISM-research may receive **only** the following live-derived information:

- `RedactedDiagnosticsSummary` (per-market)

It MUST NOT receive:
- raw trades, order books, participant identifiers, or any replayable feed
- any payload containing credentials or session material

### 3.2 Frozen artifacts (research → live)
Research may provide live workflows only:
- `FrozenArtifact` references (id + checksum + created_at + description)

Research MUST NOT provide:
- mutable parameter blobs without a checksum
- “latest” pointers that can change without version bumps

---

## 4) Run artifacts (append-only; audit-required)

### 4.1 Location
Live workflow artifacts are written under:

- `runs/<run_id>/live_kalshi/…` (see `src/prism_director/live_kalshi/artifacts.py`)

Market discovery artifacts are written under:

- `runs/<run_id>/market_discovery/…` (see `src/prism_director/market_discovery/workflow.py`)

### 4.2 Invariants
- Runs are **append-only**: do not edit artifacts in-place after publication.
- Artifacts MUST include:
  - `run_id`
  - `workflow` name
  - `created_at` (UTC, ISO-8601 Z)
  - `git_commit` (or `UNKNOWN`)
  - `schema_versions` snapshot
  - `config_snapshot` (redacted)

---

## 5) Stage 1 vs Stage 2 intent (operational)

### Stage 1 — foundation (plumbing correctness)
Stage 1 success is defined by:
- router isolation holds (no forbidden routes)
- schema validation passes
- artifacts are produced and redacted
- live loop can run mock-first and (optionally) live read-only

### Stage 2 — discovery criteria evaluation
Stage 2 success is defined by:
- market discovery produces a justified candidate set
- scoring and thresholds are reproducible from artifacts
- selection does not rely on unlogged heuristics

**Canonical criteria inputs** (must be present in discovery artifacts, directly or via raw capture):
- `status` is `open` (or `active`)
- `close_time` at least `min_hours_to_close` hours in the future
- `volume` ≥ `volume_threshold` (adaptive lowering is permitted but MUST be logged as `used_volume_threshold`)
- `spread = ask - bid` satisfies `0 ≤ spread ≤ max_spread`
- prices are normalized to probabilities in `[0,1]`

**Canonical scoring** (must be reproducible from `market_scores.csv`):
- component scores in `[0,1]`: liquidity, spread tightness, volume, time-to-expiry, price-variability
- `PRISM_RESEARCH_SCORE` as a fixed-weight sum (weights documented in artifacts)

(Details in `VERSIONING_AND_PROMOTION_POLICY.md` and `ARTIFACT_SCHEMA.md`.)

---

## 6) Non-compliance
If any of the following occurs, the run is **invalid** and must not be used as evidence:
- direct PRISM-kalshi ↔ PRISM-research communication
- artifacts contain unredacted secrets
- payload type not on the allow-list
- schema validation is bypassed
- artifacts are modified after-the-fact without version/promotion procedure
