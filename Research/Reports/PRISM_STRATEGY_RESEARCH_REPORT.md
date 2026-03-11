# PRISM Strategy Research Report (Stage M6)

## Scope and inputs
This report synthesizes:
- `/home/node/.openclaw/workspace/kalshi-strategy/strategy_backtest_results.csv`
- `/home/node/.openclaw/workspace/kalshi-strategy/strategy_comparison_report.md`
- `/home/node/.openclaw/workspace/kalshi-strategy/EXECUTION_MODELING_REPORT.md`
- `/home/node/.openclaw/workspace/prism-director/STRATEGY_RESEARCH_INTERPRETATION_NOTES.md`
- `/home/node/.openclaw/workspace/prism-backtesting/SETTLEMENT_CONVERGENCE_ANALYSIS.md`

## Quantitative snapshot
| strategy | trades | hit rate | avg realized edge | sharpe proxy | profit factor | total pnl |
|---|---:|---:|---:|---:|---:|---:|
| Top-K Ranking | 30 | 0.4667 | 0.3262 | 3.4531 | 6.0873 | 18,405.06 |
| Edge Threshold | 29 | 0.4483 | 0.3234 | 3.4510 | 6.0597 | 18,305.23 |
| Posterior Confidence Weighting | 16 | 0.3750 | 0.2034 | 1.5616 | 3.2636 | 5,401.34 |
| Mean Reversion | 28 | 0.5000 | -0.3544 | -3.8291 | 0.1301 | -5,674.84 |

Additional diagnostics:
- Settlement timestamp join coverage: **0/30 matched rows (0.0%)**.
- Temporal depth: median snapshots/contract **1.0**; contracts with exactly one snapshot **100%**.
- Trade sample sizes are small (**16–30 trades** per strategy).
- Outcome label uses proxy (`posterior_probability >= 0.5`) due missing settlement ground truth.

## Required questions

### 1) Did any strategy produce statistically significant returns?
**Conclusion: No, not with defensible inference under current data conditions.**

Why:
- All reported performance is based on a **proxy outcome**, not realized settlement outcomes.
- Temporal-depth and join diagnostics show no true time-to-settlement linkage (0 matched settlement timestamps; 1 snapshot/contract), so persistence and independence assumptions required for significance tests are not met.
- Sample sizes are limited (16–30 trades), and observed hit rates are not clearly separated from 50% under small-sample uncertainty (e.g., Top-K 14/30 wins; Edge Threshold 13/29 wins).

Interpretation: Sharpe/profit metrics are useful as **directional proxy evidence only**, not confirmation of statistically significant tradable alpha.

### 2) Were edges stable or transient?
**Conclusion: Evidence supports transient (or unverified) edges, not demonstrated stability.**

Evidence:
- Both best strategies have very similar proxy outcomes (Top-K vs Edge Threshold), suggesting concentration on the same narrow opportunity set rather than robust cross-regime behavior.
- Temporal-depth guardrail fails structurally: each contract appears once, preventing any within-contract time stability check.
- Without multi-snapshot trajectories, edge persistence across the pre-settlement window cannot be validated.

### 3) Did posterior uncertainty improve performance?
**Conclusion: No.**

Evidence:
- Posterior Confidence Weighting underperformed Top-K/Edge Threshold on all key metrics:
  - Sharpe proxy: **1.56** vs **~3.45**
  - Hit rate: **0.375** vs **~0.45–0.47**
  - Avg realized edge: **0.203** vs **~0.323–0.326**
  - Total PnL: **5.4k** vs **~18.3k–18.4k**
- Under this proxy-outcome framework, explicit posterior confidence weighting reduced rather than improved observed performance.

### 4) Are additional model improvements required?
**Conclusion: Yes — required before production-governed confidence can be upgraded.**

Priority improvements:
1. Replace proxy outcomes with **true settlement-labeled outcomes**.
2. Restore temporal observability: minimum **>=3 snapshots/contract** across the decision window.
3. Re-run strategy tests with larger sample depth and explicit out-of-sample split/regime slicing.
4. Re-estimate execution realism with validated liquidity/depth fields (current liquidity field noted as all-zero in report context).
5. Add formal uncertainty reporting (confidence intervals / bootstrap on edge and PnL) once settlement labels and temporal depth are fixed.

## Decision
**Final stage decision: CONDITIONAL_GO**

Rationale:
- Positive proxy-based signal exists for Top-K/Edge Threshold, but guardrail-critical data limitations (proxy labels, 0 settlement joins, single-snapshot depth) prevent a clean GO on statistical reliability.
- Proceed only as controlled research continuation with mandatory data/model remediation.

## Explicit limitations
- **Proxy outcome limitation:** outcomes derived from posterior thresholding, not actual settlement resolution.
- **Temporal-depth limitation:** 30/30 contracts have only one snapshot; persistence cannot be measured.
- **Inference limitation:** reported returns are not sufficient to claim statistically significant profitability under production standards.
