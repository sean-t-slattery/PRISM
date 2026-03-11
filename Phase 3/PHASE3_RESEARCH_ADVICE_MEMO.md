# Phase 3 Research Advice Memo (P3-M3)

## Audience
PRISM Research / Execution leadership.

## Objective
Provide actionable, no-overclaiming guidance for Phase 3 under current empirical constraints, while explicitly answering the eight required research questions and defining minimum viable dataset (MVD) requirements by analysis type.

Evidence basis:
- `P3_M0_TEMPORAL_DIAGNOSIS.md`
- `P3_M0_SETTLEMENT_DIAGNOSIS.md`
- `PRISM_STRATEGY_RESEARCH_REPORT.md`
- `STRATEGY_RESEARCH_INTERPRETATION_NOTES.md`
- `P3_M3_RESEARCH_GUIDANCE.md`

---

## Executive Decision
**Status: CONDITIONAL_GO (research-only).**

Why:
- temporal depth insufficient (single-snapshot contracts),
- settlement linkage absent in strategy-evaluation path,
- outcomes are proxy-labeled rather than settlement-realized,
- sample support remains exploratory.

No strategy-level profitability or persistence claim is decision-eligible until these are corrected.

---

## Required Research Questions (Explicit)

### 1) Single-snapshot invalidation
**Answer:** Yes, single-snapshot structure invalidates temporal claims.

With one timestamp per contract, temporal learning and persistence are not identified. Any claim about convergence, drift, or stability over time is untestable in this run and must be labeled non-inferable.

### 2) Settlement distortions
**Answer:** Settlement linkage failure materially distorts all strategy metrics.

If settlement truth is missing and proxy labels are used, hit rate/edge/PnL quantify agreement with internal thresholds, not real contract outcomes. This introduces outcome substitution bias and undermines economic interpretation.

### 3) Minimum snapshot depth for credible Beta-Binomial
**Answer:**
- **Minimum viable:** >=3 strictly increasing snapshots per contract.
- **Credible for persistence diagnostics:** >=5 snapshots per contract.

Below these levels, update dynamics cannot be separated from capture noise or single-interval artifacts.

### 4) Edge persistence effects
**Answer:** Not currently estimable; expected to be horizon-sensitive once depth exists.

Under proper panels, persistence would be evidenced by repeated sign-consistent edge across pre-settlement intervals. Current data cannot test this.

### 5) Conditions for meaningful small mispricing
**Answer:** Small mispricing is meaningful only if it is settlement-grounded, persistent long enough to execute, and larger than friction/estimation uncertainty.

Absent those conditions, small edges are observationally equivalent to noise.

### 6) Strategy-family sensitivity
**Answer:** Current ranking is exploratory, not definitive.

Top-K and edge-threshold families currently outperform confidence-weighted and mean-reversion under proxy evaluation, but sensitivity conclusions remain provisional until settlement-grounded reevaluation.

### 7) Viable strategies under partial data
**Answer:** Only research triage strategies are viable.

Use partial data for candidate ranking and instrumentation checks only. Do not use it for production thresholds, sizing rules, or statistical significance claims.

### 8) Minimum inference-readiness conditions
**Answer:** Inference-ready requires all of the following:
1. settlement linkage coverage >=95% on scored rows,
2. settlement-realized labels for 100% of final-scored trades,
3. >=3 snapshots/contract (>=5 preferred),
4. non-degenerate row growth over capture passes,
5. uncertainty intervals on all key metrics,
6. out-of-sample/regime-sliced validation,
7. execution assumptions auditable and non-degenerate.

---

## Minimum Viable Dataset Conditions (separate definitions)

## A) MVD for Beta-Binomial Updating
Required fields:
- `contract_id`, `timestamp`, `market_implied_prob`, `posterior_prob`, `settlement_outcome`.

Required structure:
- >=30 contracts in slice,
- >=3 strictly increasing timestamps/contract (>=5 preferred),
- no duplicate `(contract_id, timestamp)` records,
- complete settlement outcomes for evaluated contracts.

Required reporting:
- interval estimates for update effects,
- sparse-bin quarantine with explicit exclusions.

## B) MVD for Posterior Calibration
Required fields:
- predicted probabilities,
- settlement-realized outcomes,
- timestamp or evaluation-horizon identifier.

Required structure:
- enough observations per calibration bin for stable error bars,
- consistent horizon alignment between prediction and realized outcome.

Required reporting:
- reliability diagram,
- Brier/log-loss,
- bin-level confidence intervals,
- below-threshold bins excluded from claim-eligible conclusions.

## C) MVD for Strategy Testing
Required fields:
- timestamped signal and decision records,
- execution price/size assumptions,
- settlement-realized outcomes,
- strategy family and parameter metadata,
- split tags for train/validation (or regime/time split).

Required structure:
- >=95% settlement linkage coverage,
- >=3 snapshots/contract minimum for temporal-sensitive strategies,
- sufficient per-strategy sample for bootstrap intervals.

Required reporting:
- hit rate/edge/PnL with intervals,
- out-of-sample or regime-slice results,
- explicit excluded-universe accounting.

---

## No-Overclaiming Policy (mandatory text)

> Current Phase 3 outputs are exploratory diagnostics, not evidence of statistically validated alpha.

> Reported hit rate, edge, Sharpe-proxy, and PnL are not claim-eligible unless computed on settlement-realized outcomes with sufficient temporal depth and sample support.

> With one-snapshot-per-contract data, persistence/convergence claims are not identifiable in this run.

> Beta-Binomial temporal-update claims require repeated within-contract observations and settlement-grounded evaluation; absent these, outputs are hypothesis-generating only.

> Any GO label before settlement-linkage and temporal-depth gate clearance must be published as **CONDITIONAL_GO (research-only)**.

---

## Stage Gates (recommended)

1. **Gate 1: Settlement Truth Integrity** — canonical joins, no conflicting outcomes.
2. **Gate 2: Temporal Sufficiency** — >=3 snapshots (>=5 preferred), proven row growth.
3. **Gate 3: Bayesian/Calibration Credibility** — update + calibration intervals, sparse-bin controls.
4. **Gate 4: Strategy Inference** — settlement-grounded scoring with OOS/regime validation.
5. **Gate 5: Claim Eligibility** — promotion from exploratory to decision-eligible only after all prior gates pass.

---

## If Full Completeness Is Impossible Tonight: Prioritized Action Order

1. **Repair settlement linkage first** (highest leverage; removes proxy-outcome dependence for a subset).
2. **Construct a strict claim-eligible subset** with unambiguous settlement outcomes and complete joins.
3. **Capture temporal depth on that subset** to >=3 timestamps quickly (push toward >=5).
4. **Run Beta-Binomial + calibration diagnostics with uncertainty intervals** on subset only.
5. **Run strategy comparison on subset (research-only label)** with explicit exclusions.
6. **Carry forward only interval-supported findings; defer production language.**

This sequencing maximizes inferential value tonight without violating claim discipline.

---

## Recommended leadership instruction
Proceed with targeted data-repair and subset-based revalidation now; prohibit production-readiness claims until settlement-grounded and temporally sufficient evidence clears all gates.