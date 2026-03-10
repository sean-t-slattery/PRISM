# LIVE MARKET EVALUATION METHODS

## Purpose
This document defines **scientifically valid live-market diagnostics** for PRISM when outcomes are not yet settled. These diagnostics evaluate model behavior, consistency, and market interaction quality — **not profitability**.

## Core Principle
In an all-live-universe phase, we can observe:
- model outputs (posterior probabilities, uncertainty, signal changes),
- market states (prices, spreads, liquidity, direction after signal updates),
- temporal dynamics (drift, stability, decay),

but we cannot yet observe final realized outcomes for target settlement events. Therefore:

1. We can test **internal coherence** and **external consistency with market micro/macro movement**.
2. We cannot claim **alpha, edge monetization, expected return, Sharpe, hit rate**, or any profitability metric requiring settled labels.
3. Any dashboard language must separate:
   - "scientifically meaningful now"
   - "exploratory only"
   - "prohibited for trading claims"

---

## Research-Theory Framing for All-Live-Universe

### Identification Problem
Without settled outcomes, payoff-relevant truth labels are unavailable. This creates a temporary **non-identifiability** of economic edge. Multiple models can appear plausible under live dynamics but diverge materially after settlement.

### What Is Still Testable
Even without labels, the following are testable and scientifically useful:
- distributional stability,
- posterior continuity and sensitivity,
- directionality and magnitude of market reaction to signal updates,
- uncertainty behavior over time,
- regime-dependent volatility of signals.

These tests validate whether the system behaves like a coherent probabilistic inference process rather than noise.

### False Positive Risk in Live-Only Regime
False confidence can arise from:
- short windows,
- correlated market drift,
- reflexive feedback loops (signals tracking market, not forecasting outcomes),
- selection effects (highlighting dramatic moves only),
- survivorship of instruments with high update frequency.

Hence strict guardrails are mandatory.

---

## Diagnostic Taxonomy

## A) Scientifically Meaningful Now (No Settlement Needed)
These metrics are valid for immediate scientific monitoring.

### 1) Calibration Drift (Proxy Form)
**Definition:** Monitor drift of posterior distribution and confidence bins over time relative to recent rolling baseline.

**Computation (live proxy):**
- Bin posteriors into fixed buckets (e.g., 0.05 width).
- Compare current bucket occupancy vs rolling historical occupancy using PSI/JSD/KS.
- Track drift in average confidence and entropy by asset class and horizon.

**Interpretation:** Detects model regime drift or output degeneration; not outcome calibration.

**Allowed claim:** "Posterior distribution shifted materially vs baseline."

### 2) Posterior Stability
**Definition:** Time-series smoothness/consistency of posterior estimates under incremental information.

**Computation:**
- Per instrument, measure |p_t - p_{t-1}| and higher-order jumps.
- Normalize by information arrival intensity (news/events/book change count).
- Monitor jump frequency above threshold (e.g., >10pp).

**Interpretation:** Excess instability can indicate overreaction/noise amplification.

### 3) Edge Persistence (Model-Intrinsic)
**Definition:** Persistence of positive model-implied edge sign/magnitude before execution assumptions.

**Computation:**
- Define instantaneous model edge proxy E_t = posterior-implied value - market-implied value.
- Measure sign persistence duration and autocorrelation of E_t.
- Report half-life and regime-conditioned persistence.

**Interpretation:** Persistent structured signal is more credible than flickering sign noise; still not profitability proof.

### 4) Market Movement After Posterior Change
**Definition:** Event-study style response of market prices after significant posterior updates.

**Computation:**
- Trigger events where |Δposterior| exceeds threshold.
- Measure forward market move over fixed windows (e.g., 1m, 5m, 30m, 2h).
- Evaluate directional alignment frequency and effect-size distribution.

**Interpretation:** Tests whether model updates co-move with subsequent market repricing. This is reaction consistency, not final outcome edge.

### 5) Uncertainty Decay
**Definition:** Whether model uncertainty decreases as information accumulates toward resolution.

**Computation:**
- Track entropy/variance of posterior trajectory by time-to-event.
- Estimate slope of uncertainty vs time and event density.
- Detect anomalous uncertainty expansion late in lifecycle.

**Interpretation:** Healthy inference often exhibits controlled uncertainty contraction; late spikes may indicate instability or missing information channels.

### 6) Signal Volatility
**Definition:** Volatility of standardized signal values over time and across regimes.

**Computation:**
- Compute rolling std of signal z-scores.
- Segment by market regime, liquidity bucket, and event proximity.
- Flag volatility clustering and structural breaks.

**Interpretation:** Distinguishes adaptive sensitivity from noisy thrashing.

---

## B) Exploratory Only (Hypothesis-Generating)
These are useful for research ideation but too confounded for operational claims.

1. **Cross-sectional "would-have" rankings** without settlement labels.
2. **Paper PnL simulations** using assumed fills/slippage before outcomes settle.
3. **Ad hoc threshold sweeps** tuned on short live windows.
4. **Narrative case studies** of selected instruments/events.

**Rule:** Keep exploratory outputs clearly watermarked "NOT VALIDATION".

---

## C) Prohibited for Trading Claims (Until Settlement Data)
Never use these for strategy validation in current phase:

1. Profitability claims (PnL, Sharpe, CAGR, win rate, information ratio).
2. Statements of predictive accuracy on event outcomes.
3. Claims of true calibration (Brier/log-loss reliability vs realized outcomes).
4. Capacity/scalability claims derived from hypothetical fills only.
5. Any investor-facing "edge proven" language.

---

## Operational Guardrails

1. **Language Guardrail**
   - Required wording: "live diagnostic", "behavioral consistency", "pre-settlement".
   - Forbidden wording: "profitable", "validated alpha", "production-ready edge".

2. **Statistical Guardrail**
   - Report confidence intervals / bootstrap bands for all live diagnostics.
   - Enforce minimum sample/event counts before metric display.
   - Freeze metric definitions per phase; no opportunistic redefinition.

3. **Selection Guardrail**
   - Pre-register event thresholds and lookahead windows.
   - Include all triggered events; no cherry-picking.

4. **Monitoring Guardrail**
   - Drift alerting with severity tiers.
   - Hard fail on data latency anomalies and feed interruptions.
   - Maintain audit log of model version, data version, and computation timestamp.

5. **Decision Guardrail**
   - Diagnostics can gate research continuation, not capital allocation claims.
   - Any trading policy change requires settled-outcome backfill review.

---

## Recommended Reporting Template
For every metric panel include:
- metric definition,
- why settlement not required,
- confidence interval,
- known confounders,
- claim class (Meaningful Now / Exploratory / Prohibited).

---

## Bottom Line
In Phase 3 all-live conditions, the scientifically honest goal is to verify:
- model coherence,
- temporal stability,
- market-consistent signal behavior,

while explicitly avoiding profitability or predictive-accuracy claims until settlement outcomes are observed and audited.