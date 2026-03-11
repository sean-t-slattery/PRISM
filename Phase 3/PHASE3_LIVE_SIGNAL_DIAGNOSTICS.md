# PHASE 3 LIVE SIGNAL DIAGNOSTICS

## Scope
This framework is for **pre-settlement live monitoring** only.

### Critical Constraint
Because outcomes are not settled, we do **not** have realized labels for target events. Therefore, profitability and true predictive performance cannot be identified yet.

---

## Why Profitability Claims Are Not Allowed Yet
Without settlement outcomes, we cannot validly measure:
- realized hit rate,
- realized PnL,
- Sharpe/information ratio,
- true calibration (predicted probability vs realized frequency),
- outcome-linked alpha persistence.

Any such claim would rely on assumptions or proxies and is vulnerable to:
- lookahead contamination,
- market drift confounding,
- fill/slippage fantasy,
- selection/cherry-picking bias.

**Policy:** No profitability or edge-validation claims until sufficient settled-outcome audits are complete.

---

## Classification Matrix

## 1) Scientifically Meaningful Now (allowed)
These do not require settlement labels and are valid for immediate scientific monitoring.

### A. Calibration Drift (distributional proxy)
- Track shifts in posterior distribution vs rolling baseline (PSI/JSD/KS).
- Use for drift detection, not outcome calibration.

### B. Posterior Stability
- Monitor |Δposterior|, jump rates, and update smoothness adjusted for info arrival.
- Detect overreaction/noise amplification.

### C. Edge Persistence (model-intrinsic)
- Track sign persistence/autocorrelation of model-implied edge proxy vs market-implied baseline.
- Indicates structure vs flicker; not profit proof.

### D. Market Movement After Posterior Change
- Event study on forward market movement after significant posterior updates.
- Measures repricing alignment, not final prediction correctness.

### E. Uncertainty Decay
- Track entropy/variance vs time-to-event and information density.
- Healthy systems often show controlled uncertainty contraction.

### F. Signal Volatility
- Rolling volatility of standardized signals by regime/liquidity/time-to-event.
- Detect instability and regime breaks.

---

## 2) Exploratory Only (hypothesis-generating)
Useful internally, but not valid for trading or performance claims.

- Short-window ranking experiments without settled labels.
- Counterfactual paper-trade snapshots with assumed execution.
- Threshold/parameter tuning on limited live windows.
- Selected anecdotal case studies.

**Required label:** `EXPLORATORY ONLY — NOT VALIDATION`.

---

## 3) Prohibited for Trading Claims (disallowed)
Do not use these in Phase 3 communications:

- "Strategy is profitable" / "alpha is proven".
- Sharpe, CAGR, win rate, realized expectancy claims.
- Outcome accuracy claims (AUC, Brier, log-loss) without settled labels.
- Capacity/scaling claims from hypothetical fills only.
- Any investor-facing statement implying validated economic edge.

---

## False Positive Risk in All-Live-Universe
Main failure modes:
- common-trend illusion (model and market both drifting),
- reflexivity (signal mirrors market instead of forecasting outcomes),
- sparse-event overinterpretation,
- selective reporting of dramatic examples,
- unstable diagnostics under feed latency/data gaps.

Mitigation:
- pre-registered event definitions,
- full-event inclusion (no cherry-pick),
- confidence intervals/bootstrap uncertainty,
- minimum sample thresholds,
- strict versioned audit logging.

---

## Operational Guardrails
1. **Communication guardrail:** always use "pre-settlement diagnostics" language.
2. **Method guardrail:** fixed metric definitions during phase; no moving goalposts.
3. **Data guardrail:** fail-safe on latency/feed integrity issues.
4. **Governance guardrail:** diagnostics inform research continuation only, not trading-profit claims.
5. **Transition guardrail:** profitability assessment only after settlement backfill and outcome-linked audit pass.

---

## Decision Standard for Phase 3
Phase 3 success means:
- diagnostics are stable,
- drift is monitored and explainable,
- signal behavior is coherent and reproducible,

not that the strategy is profitable.
