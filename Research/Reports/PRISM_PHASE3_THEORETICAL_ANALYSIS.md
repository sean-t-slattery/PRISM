# PRISM Phase 3 Theoretical Analysis (P3-M3)

## Purpose
This document provides a theory-first, evidence-grounded interpretation of current Phase 3 failures and defines what is and is not inferable under the observed data regime.

Primary evidence base:
- `P3_M0_TEMPORAL_DIAGNOSIS.md`
- `P3_M0_SETTLEMENT_DIAGNOSIS.md`
- `PRISM_STRATEGY_RESEARCH_REPORT.md`
- `STRATEGY_RESEARCH_INTERPRETATION_NOTES.md`
- `P3_M3_RESEARCH_GUIDANCE.md`

---

## A. Core Identification Problem

Current Phase 3 data are structurally insufficient for causal claims because three identification prerequisites fail simultaneously:

1. **Temporal observability failure**: one snapshot per contract (distribution `{1: 30}`), with 0/30 contracts meeting >=3 snapshots and failure of >=5 timestamp alignment sufficiency.
2. **Settlement linkage failure**: strategy-evaluation join reports 0/30 settlement timestamp matches.
3. **Outcome truth failure**: outcomes are proxy-labeled (`posterior_probability >= 0.5`) instead of settlement-realized labels.

The theoretical consequence is that estimated edge is not identified as market inefficiency; it is a conditional artifact of model-proxy agreement under sparse, non-linked observations.

---

## B. Required Questions: Answers

## 1) Single-snapshot invalidation
A single snapshot per contract invalidates any claim requiring temporal dynamics, including:
- persistence of mispricing,
- convergence speed toward settlement,
- update efficacy of sequential Bayesian learning,
- decay/half-life of edge.

With one point, each contract contributes only cross-sectional dispersion, not a trajectory. Any “temporal” conclusion from this structure is non-identifiable and must be labeled untestable.

## 2) Settlement distortions
When settlement linkage is absent (0/30 in strategy-evaluation path), the objective target variable is missing. Proxy labels create three distortions:
- **Outcome substitution bias**: performance reflects agreement with model thresholding, not market truth.
- **Direction bias**: threshold calibration errors can inflate or suppress apparent hit rates asymmetrically.
- **Economic distortion**: PnL-like metrics lose real-world interpretability because payoffs are not settlement-grounded.

Hence reported Sharpe/profit factors are exploratory diagnostics, not tradability evidence.

## 3) Minimum snapshot depth for credible Beta-Binomial
### Minimum viable depth
- **Hard minimum**: >=3 strictly increasing snapshots per contract.
- **Credible minimum for persistence diagnostics**: >=5 snapshots per contract.

Rationale:
- <3 points cannot discriminate monotone correction vs noise.
- 3 points allow minimal directionality checks.
- 5 points allow basic local stability/sensitivity and reduces over-reliance on any single interval.

Depth must be paired with actual row growth across capture passes (new `(market_ticker, timestamp)` tuples), not repeated-state replay.

## 4) Edge persistence effects
Persistence is currently not estimable. Under valid temporal panels, expected effects are:
- If edge decays quickly, ranking strategies should only work in narrow horizons.
- If edge persists, threshold/ranking methods should retain signal across multiple pre-settlement intervals.
- Confidence-weighted methods become useful only if posterior confidence maps to persistence rather than static calibration artifacts.

Present data cannot adjudicate these hypotheses.

## 5) Conditions for meaningful small mispricing
Small mispricing can be meaningful only when all hold:
1. Mispricing exceeds friction/execution error bounds.
2. Sign and magnitude persist long enough to be actionable.
3. Estimates are settlement-grounded and interval-supported.
4. Effect remains after out-of-sample or regime-slice validation.

Without these, small edges are indistinguishable from microstructure noise and sampling error.

## 6) Strategy-family sensitivity
Observed ordering (Top-K ≈ Edge Threshold >> Confidence Weighting > Mean Reversion) is not yet robustly interpretable because evaluation is proxy-based and low-n. Still, it suggests provisional sensitivity:
- **Ranking/threshold families** are less parameter-fragile under sparse data.
- **Confidence-weighted family** is highly sensitive to calibration quality; with poor truth linkage it can underperform.
- **Mean-reversion family** appears sign-fragile under current regime and likely requires richer temporal structure.

Conclusion: family comparison is exploratory only until settlement-grounded reevaluation.

## 7) Viable strategies under partial data
Under partial data (proxy labels, shallow depth), only **research-prioritization strategies** are viable:
- coarse ranking diagnostics,
- hypothesis screening,
- instrument selection for future validation.

Not viable under partial data:
- capital allocation rules,
- production thresholds,
- durability/significance claims.

## 8) Minimum inference-readiness conditions
Inference-ready status requires all gates:
1. Settlement linkage coverage >=95% for scored rows.
2. Ground-truth settlement outcome labels for 100% of final scored trades.
3. Temporal depth >=3 per contract (>=5 preferred).
4. Non-degenerate temporal growth (new rows per pass).
5. Adequate per-strategy sample support with interval estimates.
6. Out-of-sample or regime-sliced validation.
7. Execution assumptions non-degenerate and auditable.

Failure on any gate implies exploratory-only classification.

---

## C. Minimum Viable Dataset Definitions

## C1) Beta-Binomial updating dataset (MVD-BB)
Required columns:
- `contract_id`, `timestamp`, `pre_settlement_state`, `implied_prob`, `posterior_prob`, `eventual_settlement_outcome`.

Required structure:
- >=30 contracts in analysis slice (minimum breadth),
- >=3 timestamps/contract (>=5 preferred), strictly increasing,
- no duplicate `(contract_id, timestamp)` rows,
- settlement outcome available for all evaluated contracts.

Required support:
- each update bucket/bin must have sufficient observations for interval estimation (no claim from sparse singleton bins),
- report posterior movement intervals, not point shift only.

## C2) Posterior calibration dataset (MVD-CAL)
Required elements:
- settlement-realized binary outcomes,
- predicted probabilities on identical evaluation horizon,
- enough observations per calibration bin for stable error bars.

Required outputs:
- reliability curve + Brier/log-loss summary,
- confidence intervals by bin,
- explicit exclusion list for bins below support threshold.

## C3) Strategy testing dataset (MVD-ST)
Required elements:
- settlement-grounded labels,
- timestamped decision records,
- executable price/size assumptions and costs,
- train/validation (or time/regime split) metadata.

Required minima:
- >=95% settlement linkage coverage,
- >=3 timestamps/contract (>=5 preferred) for persistence-sensitive strategies,
- per-strategy sample size sufficient for bootstrap/interval reporting,
- all final metrics reported with uncertainty intervals.

---

## D. No-Overclaiming Policy Language (Mandatory)

Use verbatim until all inference-readiness gates pass:

> **No-overclaiming statement:** Current Phase 3 outputs are exploratory diagnostics, not evidence of statistically validated alpha. Reported hit rate, edge, Sharpe-proxy, and PnL are not claim-eligible unless computed on settlement-realized outcomes with sufficient temporal depth and sample support.

> **Temporal discipline statement:** With one-snapshot-per-contract data, persistence or convergence claims are not identifiable and must be treated as untestable in this run.

> **Beta-Binomial discipline statement:** Beta-Binomial time-update claims require repeated within-contract observations and settlement-grounded evaluation; absent these, results are hypothesis-generating only.

> **Strategy discipline statement:** Strategy rankings under proxy labels may inform internal prioritization but must not be presented as production-readiness, statistical significance, or durable edge.

---

## E. Recommended Stage Gates (P3-M3 forward)

### Gate 0 — Data Integrity (must pass)
- deterministic contract key mapping,
- zero conflicting settlement outcomes,
- logged data version/hash.

### Gate 1 — Settlement Truth (must pass)
- >=95% settlement linkage coverage,
- 100% settlement labels for final scoring set.

### Gate 2 — Temporal Sufficiency (must pass)
- >=3 snapshots/contract minimum,
- >=5 snapshots/contract preferred for persistence tests,
- proven incremental row growth across passes.

### Gate 3 — Bayesian Update Credibility (must pass)
- Beta-Binomial update diagnostics with interval reporting,
- sparse-bin exclusions disclosed.

### Gate 4 — Strategy Inference (must pass)
- uncertainty intervals on hit rate/edge/PnL,
- out-of-sample or regime split success,
- execution realism checks non-degenerate.

### Gate 5 — Claim Eligibility
- only after Gates 0–4 pass can claims move from exploratory to decision-eligible.
- otherwise enforce label: **CONDITIONAL_GO (research-only)**.

---

## F. If Full Data Completeness Is Impossible Tonight: Prioritization Order

1. **Settlement truth path repair first**
   - Restore canonical key mapping and settlement join integrity.
   - Objective: eliminate proxy-only scoring for the highest-confidence subset.

2. **Create a claim-eligible subset rather than waiting for full universe completeness**
   - Build a strict subset where settlement linkage is complete and unambiguous.
   - Score only this subset for any interim inference.

3. **Add temporal depth on the same subset**
   - Achieve >=3 snapshots/contract immediately; target >=5 where feasible.
   - Verify strict timestamp monotonicity and row growth.

4. **Run Beta-Binomial and calibration diagnostics with intervals on the subset**
   - Report uncertainty and explicitly quarantine sparse bins.

5. **Only then run strategy comparison (research-only label retained unless all gates pass)**
   - Produce uncertainty-bounded metrics and mark remaining unmatched data as excluded.

6. **Defer production-like claims until full gate clearance**
   - If any gate remains open, publish only **CONDITIONAL_GO (research-only)**.

## Final Theoretical Position
Given current evidence, Phase 3 outputs should be treated as **hypothesis-generation under partial observability**, not alpha validation. The dominant risks are not model-form complexity but data-identification failure (temporal depth, settlement truth, and linkage consistency). Correcting these preconditions is the shortest path to credible Bayesian and strategy inference.