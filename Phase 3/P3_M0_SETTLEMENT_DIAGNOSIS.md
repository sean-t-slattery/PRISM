# P3/M0 Settlement & Outcome Linkage Diagnosis

## Executive diagnosis
The prior run fails the core linkage prerequisite for valid backtesting: **settlement-linkage coverage is effectively zero at the strategy-evaluation interface**, and outcome labels are proxy-derived rather than settlement-realized. As a result, reported strategy edge/Sharpe/PnL are **non-causal proxy diagnostics**, not evidence of tradable alpha.

---

## 1) Quantified failure mode

### 1.1 Settlement-linkage failure (hard failure)
- Settlement convergence join: **0/30 observations matched to settlement timestamps (0.0%)** in market-history-to-contract linkage. [C1]
- Strategy-stage failure analysis confirms settlement linkage failure: **0/30 rows matched**. [C2]
- Despite a look-ahead report showing 21/30 settlement-resolved posterior rows, this does **not** repair the backtest settlement join used in convergence/strategy evaluation (still 0/30), indicating **pipeline-level linkage inconsistency between datasets/stages**. [C3][C1]

### 1.2 Outcome-linkage failure (hard failure)
- Strategy outcomes are scored using proxy label `posterior_probability >= 0.5`, not realized settlement outcomes. [C4][C5][C6]
- Therefore realized-edge/PnL metrics are conditional on model proxy agreement, not contract resolution truth.

### 1.3 Temporal-depth co-failure (amplifier)
- Median snapshots per contract: **1.0**; **100%** of contracts have exactly one snapshot. [C1]
- Temporal guardrail requires >=3 snapshots/contract and is failed (0/30 meeting requirement in related stage summaries). [C7]
- This blocks persistence/convergence testing and magnifies settlement-linkage uncertainty.

### 1.4 Statistical-power and inference fragility
- Strategy trade counts are only **16–30** per strategy. [C4][C5]
- Even strongest reported strategies (Top-K/Edge) therefore cannot support defensible significance claims under proxy labels + zero settlement join in evaluation path. [C4][C2]

---

## 2) Impact on inference and strategy claims

### 2.1 Claims invalidated or downgraded
1. **“Statistically significant returns”** → **Not supportable** under current linkage state. [C4][C2]
2. **“Stable edge”** → **Not testable** with one snapshot/contract and no matched settlement timeline in convergence analysis. [C1][C4]
3. **“Posterior-uncertainty weighting helps”** → Currently **negative/unsupported** (underperforms on hit rate, Sharpe proxy, and PnL), and still only proxy-evaluated. [C4][C5]
4. **Any GO claim for production-readiness** → Must be treated as **contradicted by guardrail evidence** (strategy comparison reports GO, but stage-level and research reports retain CONDITIONAL_GO due to linkage/data failures). [C5][C2][C4]

### 2.2 Practical inference consequence
Current backtest outputs are best interpreted as **internal ranking diagnostics under proxy outcomes**, not economic performance estimates. Point estimates (e.g., ~18.4k PnL Top-K) are **not settlement-grounded** and should be excluded from investment decision logic until linkage is repaired. [C5][C4][C6]

---

## 3) Minimum data-linkage requirements for Phase 3 (gate criteria)

Phase 3 should not proceed to claim-level performance inference until all minimum linkage gates below are met.

### 3.1 Settlement-linkage minimums
1. **Primary join coverage gate:** >=95% of backtest rows must have unambiguous settlement timestamp + settlement outcome linkage by canonical market key (ticker/event mapping with deterministic precedence).
2. **Zero-ambiguity gate:** 0 duplicate or conflicting settlement outcomes per market key.
3. **Freshness gate:** settlement metadata snapshot timestamped and versioned; no stale contract states in evaluation slice.

### 3.2 Outcome-linkage minimums
1. **Ground-truth label gate:** 100% of scored trades must use realized settlement outcome labels (proxy labels prohibited for final metrics).
2. **Proxy quarantine gate:** if proxy labels are used for exploratory diagnostics, outputs must be partitioned and explicitly excluded from performance claims.

### 3.3 Temporal linkage minimums
1. **Depth gate:** >=3 strictly increasing snapshots/contract minimum (prefer >=5 for persistence checks), matching existing guardrail intent. [C7][C1]
2. **Pre-settlement observability gate:** sufficient matched rows across pre-settlement intervals to evaluate convergence exclusion windows empirically (not all-NaN time-to-settlement distributions). [C1]

### 3.4 Inference-readiness minimums
1. **Sample gate:** minimum trade counts per strategy/regime sufficient for interval estimation (exact n threshold to be fixed by risk policy, but current n=16–30 is insufficient for strong claims). [C4][C2]
2. **Uncertainty gate:** confidence intervals / bootstrap intervals on hit rate, edge, and PnL must be reported before GO consideration. [C2][C4]
3. **Out-of-sample gate:** regime/time-split validation required before promoting any strategy claim. [C4]

---

## 4) Immediate Phase 3 implementation checklist (M0 blockers)
- Rebuild settlement join path end-to-end and reconcile why look-ahead path resolves 21/30 while convergence path resolves 0/30. [C3][C1]
- Recompute backtests with settlement-realized labels only. [C4][C2]
- Re-ingest temporal snapshots until depth gate is met across optimized universe. [C7][C1]
- Re-issue strategy report with explicit “proxy vs settlement” split and remove GO status until linkage gates pass. [C5][C2][C4]

---

## Citation anchors
- **[C1]** `/home/node/.openclaw/workspace/prism-backtesting/SETTLEMENT_CONVERGENCE_ANALYSIS.md`
- **[C2]** `/home/node/.openclaw/workspace/prism-backtesting/STAGE_FAILURE_ANALYSIS.md`
- **[C3]** `/home/node/.openclaw/workspace/prism-data/LOOKAHEAD_BIAS_VALIDATION_REPORT.md`
- **[C4]** `/home/node/.openclaw/workspace/prism-director/PRISM_STRATEGY_RESEARCH_REPORT.md`
- **[C5]** `/home/node/.openclaw/workspace/kalshi-strategy/strategy_comparison_report.md`
- **[C6]** `/home/node/.openclaw/workspace/prism-director/STRATEGY_RESEARCH_INTERPRETATION_NOTES.md`
- **[C7]** `/home/node/.openclaw/workspace/prism-director/KALSHI_RUN_002_GUARDRAIL_SUMMARY.md`
- **[C8]** `/home/node/.openclaw/workspace/prism-data/posterior_validation_report.md` (posterior integrity pass context; does not resolve settlement linkage)
