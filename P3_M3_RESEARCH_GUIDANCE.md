# P3/M3 Research Guidance: Correction Scope and Claim Discipline

## Purpose
This memo defines what remains invalid before correction, the minimum empirical conditions required for meaningful Beta-Binomial and strategy claims, and strict no-overclaiming language for Phase 3.

---

## 1) Conclusions that remain invalid pre-correction

Until settlement linkage and temporal depth are corrected, the following conclusions are not valid:

1. **“Any strategy has statistically significant profitability.”**  
   Invalid because current performance is computed on proxy outcomes (`posterior_probability >= 0.5`), not realized settlement labels, with small n (16–30 trades).

2. **“Observed edge is stable/persistent over time.”**  
   Invalid because contracts are single-snapshot (1 timestamp/contract), so there is no within-contract temporal path to test persistence.

3. **“Beta-Binomial temporal updating is empirically supported in this run.”**  
   Invalid because temporal updates require repeated observations over time for the same contract/regime; current data shape does not provide that support.

4. **“Posterior uncertainty weighting improves trading outcomes.”**  
   Not supported in current evidence; it underperforms Top-K/Edge under proxy labels and thus cannot be promoted as an improvement claim.

5. **“GO/production-readiness is warranted.”**  
   Invalid while guardrail-critical failures persist (0 settlement join in strategy-evaluation linkage path; depth gate failure).

---

## 2) Minimum empirical conditions for meaningful claims

### 2.1 For meaningful **Beta-Binomial** claims

Minimum conditions:

1. **Temporal panel structure per contract:**  
   At least **>=3 strictly increasing timestamps/contract** (minimum viability), with **>=5 preferred** for persistence and sensitivity diagnostics.

2. **Non-degenerate update path:**  
   Repeated observations must actually change the effective evidence set (new timestamped rows, not repeated capture state).

3. **Settlement-grounded terminal truth:**  
   Contract outcomes used for evaluating posterior correctness must be realized settlement outcomes, not posterior-threshold proxy labels.

4. **Sufficient support per update regime/bin:**  
   Avoid claims from sparse bins where posterior shifts are dominated by sampling noise; require enough observations to produce stable interval estimates.

5. **Uncertainty reporting on update effects:**  
   Posterior improvement/degradation claims must include confidence/bootstrapped intervals, not point estimates alone.

### 2.2 For meaningful **strategy-performance** claims

Minimum conditions:

1. **Settlement linkage coverage gate:**  
   Backtest scoring rows must have near-complete settlement linkage (**target >=95%**, with explicit accounting of residual unmatched rows).

2. **Ground-truth label gate:**  
   Final hit-rate/edge/PnL claims must be computed on realized settlement labels (**proxy labels prohibited for final claims**).

3. **Temporal adequacy gate:**  
   Same temporal-depth sufficiency (>=3 min, >=5 preferred) for stability/persistence statements.

4. **Sample adequacy gate:**  
   Trade counts must be high enough for interval-based inference; current n=16–30 is only exploratory.

5. **Out-of-sample/regime validation gate:**  
   Claims of robustness require holdout or regime-sliced validation; in-sample directional performance is insufficient.

6. **Execution realism gate:**  
   Liquidity/slippage assumptions must be validated and non-degenerate before translating simulated edge into tradability claims.

---

## 3) Phase 3 no-overclaiming language (use verbatim)

Use the following language in Phase 3 reports until all gates pass:

> **No-overclaiming statement (mandatory):** Current Phase 3 outputs are exploratory diagnostics, not evidence of statistically validated alpha. Reported hit rate, edge, Sharpe-proxy, and PnL are not claim-eligible unless computed on settlement-realized outcomes with sufficient temporal depth and sample support.

> **Temporal discipline statement:** With one-snapshot-per-contract data, persistence or convergence claims are not identifiable and must be treated as untestable in this run.

> **Beta-Binomial discipline statement:** Beta-Binomial time-update claims require repeated within-contract observations and settlement-grounded evaluation; absent these, results are hypothesis-generating only.

> **Strategy discipline statement:** Strategy rankings under proxy labels may inform internal prioritization but must not be presented as production-readiness, statistical significance, or durable edge.

> **Decision discipline statement:** Any GO designation before settlement-linkage and temporal-depth gates are satisfied is provisional and must be labeled **CONDITIONAL_GO (research-only)**.

---

## 4) Correction scope boundary (to prevent overreach)

Phase 3 correction scope should be limited to:
1. Restoring settlement linkage consistency end-to-end in the strategy evaluation path.
2. Restoring multi-snapshot temporal observability for optimized contracts.
3. Recomputing Beta-Binomial and strategy metrics on settlement-grounded labels.
4. Reissuing inference with interval estimates and explicit exploratory-vs-claim-eligible partitioning.

Everything else (strategy redesign, threshold optimization, or production escalation) should be deferred until these prerequisites are empirically cleared.

---

## Bottom line
Pre-correction evidence supports only **directional internal research signals**. It does **not** support statistically significant profitability, edge persistence, validated Beta-Binomial temporal learning, or production GO claims. Phase 3 must enforce strict claim discipline until settlement-linkage, temporal-depth, and inference-readiness minimums are all met.