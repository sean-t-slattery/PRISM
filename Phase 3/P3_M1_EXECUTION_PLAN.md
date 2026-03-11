# P3-M1 Execution Plan — Temporal Depth Correction

## Objective
Correct the temporal-depth insufficiency identified in P3/M0 by executing a deterministic multi-pass capture plan that produces usable intraday time series per optimized contract.

Primary success condition:
- Every optimized contract reaches **>=3 strictly increasing timestamps** (mandatory guardrail pass).
- Preferred robustness condition:
- Every optimized contract reaches **>=5 strictly increasing timestamps** (signal-alignment target).

## Inputs / Baseline
- Diagnosis: `/home/node/.openclaw/workspace/prism-director/P3_M0_TEMPORAL_DIAGNOSIS.md`
- Current temporal report: `/home/node/.openclaw/workspace/kalshi-market/TEMPORAL_DEPTH_REPORT.md`
- M2 report baseline: `/home/node/.openclaw/workspace/kalshi-market/M2_MARKET_DEPTH_REPORT.md`
- Stage-gate policy: `/home/node/.openclaw/workspace/prism-director/STAGE_GATE_CHECKLISTS.md`

Observed baseline at start of P3-M1 planning:
- Snapshot distribution: `{1: 30}`
- Contracts meeting >=3 timestamps: `0/30`
- Contracts meeting >=5 timestamps: `0/30`

## Deterministic Capture Cadence

## Universe
- Use the same optimized universe (30 contracts) from prior run.
- Do not change contract membership during this correction cycle.

## Pass schedule (single execution window)
- **Pass P0 (baseline pass):** t = 00:00
- **Pass P1:** t = +5 minutes
- **Pass P2:** t = +10 minutes
- **Pass P3:** t = +15 minutes
- **Pass P4:** t = +20 minutes

Rationale:
- P0..P2 guarantees the mandatory >=3 target if each pass appends one new timestamp/contract.
- P0..P4 targets preferred >=5 sufficiency for M3 alignment.
- 5-minute spacing avoids re-reading effectively identical market states while staying intraday.

## Per-pass capture requirements
Each pass must:
1. Capture all optimized contracts (full universe).
2. Persist fields: `market_ticker`, `timestamp`, `price_yes`, `price_no`, `volume`, `liquidity`.
3. Use append-only write behavior for time-series storage.
4. Emit a pass log with start/end time, row count before/after, and duplicate-key counts.

## Data Growth Assertions (hard checks)
After every pass `Pk (k>=1)`:
1. **Row growth assertion:**
   - `rows_after(Pk) > rows_after(Pk-1)`
2. **Unique key growth assertion:**
   - unique `(market_ticker, timestamp)` count increases strictly.
3. **Timestamp monotonicity assertion:**
   - For each contract, timestamps are strictly increasing after sort.
4. **Coverage assertion:**
   - No optimized contract omitted from pass output.

If any assertion fails, mark pass as degraded and trigger fallback handling immediately.

## Fallback Handling

## F1 — No growth in a pass
Trigger: `delta_rows == 0` or no new unique `(market_ticker, timestamp)`.
Actions:
1. Retry one time after +120 seconds.
2. If still no growth, record incident `NO_GROWTH_PASS_<id>`.
3. Continue remaining scheduled passes (do not abort whole run) to test if issue is transient.
4. Final verdict cannot be PASS if any contract remains below mandatory depth.

## F2 — Partial universe capture
Trigger: one or more optimized contracts missing in a pass.
Actions:
1. Immediate targeted recapture for missing tickers within same pass window.
2. Annotate missing/recaptured contracts in pass log.
3. If unresolved by end of pass, continue schedule and mark affected contracts as at-risk.

## F3 — Non-monotonic or duplicate timestamps
Trigger: duplicates or non-increasing timestamp sequence for any contract.
Actions:
1. De-duplicate exact key collisions in validation layer (retain first-seen raw row + log collision count).
2. Reject non-increasing records from depth counts; keep audit log.
3. Require additional pass(es) until contract reaches threshold with valid increasing timestamps.

## F4 — Insufficient depth by planned end (after P4)
Trigger: any contract has <3 valid timestamps.
Actions:
1. Extend capture with contingency passes every +5 minutes (max 3 extra passes: P5–P7).
2. Re-run depth validation after each contingency pass.
3. If still <3 for any contract after P7, declare FAIL and route rollback to M1/M2 per stage-gate policy.

## Validation & Gate Criteria

## Quantitative gate checks
- **G1 Mandatory depth:** `min_snapshots_per_contract >= 3` across full optimized universe.
- **G2 Preferred depth:** `min_snapshots_per_contract >= 5` (target; required for strong M3 readiness).
- **G3 Coverage:** all optimized contracts represented in all required artifacts.
- **G4 Integrity:** no missing required schema fields.
- **G5 Reproducibility:** pass logs + validation reports written and readable.

## PASS / FAIL decision rule
- **PASS (mandatory):** G1 + G3 + G4 + G5 all true.
- **PASS (preferred/strong):** G1..G5 true and G2 true.
- **FAIL:** any of G1, G3, G4, or G5 false after fallback/contingency budget exhausted.
- **CONDITIONAL_GO (allowed only if explicitly director-approved):** G1 true but G2 false.

## Deliverables expected from execution phase (not produced in planning)
1. Updated time-series data with multi-snapshot depth.
2. Pass-by-pass capture log.
3. Temporal depth validation report with distribution and threshold outcomes.
4. Updated M2 depth report and M3 readiness note.

## Operational Notes
- This plan is planning-only and does **not** execute collection.
- Stage advancement remains under prism-director authority.
- Any claim of temporal readiness must cite measured distribution, not scheduled intent.