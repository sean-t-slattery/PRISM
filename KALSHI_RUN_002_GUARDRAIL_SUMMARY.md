# KALSHI_RUN_002 Guardrail Summary

## Guardrails Implemented
- **Time horizon completeness** (TIME_HORIZON_FILTER_REPORT.md) passed with all 30 contracts reporting parseable `close_time` (fallbacks honored) so the pipeline can verify horizon coverage before downstream stages run.
- **Liquidity/volume gating** (LIQUIDITY_FILTER_REPORT.md) kept the volume band at [87.8, 308.95] contracts/snapshot; liquidity (0.0) passed for 30/30 contracts but only 13/30 met the volume band, leaving the combined liquidity filter in a **CONDITIONAL_GO** state that preserves volume discipline.
- **Temporal depth guardrail** (TEMPORAL_DEPTH_REPORT.md) exercised the >=3 snapshots-per-contract rule and documented the failure (all 30 contracts with exactly one timestamp); the check is implemented but unmet, and the decision stays **CONDITIONAL_GO** pending extra captures.
- **Look-ahead bias protection** (LOOKAHEAD_BIAS_VALIDATION_REPORT.md) enforces `posterior_timestamp < settlement_timestamp - cutoff`; 21/30 rows passed (the rest missing settlement timestamps), so the rule is operational but results in **CONDITIONAL_GO** because the effective training/evaluation sets are thin.
- **Posterior compatibility** (posterior_validation_report.md) shows a **PASS** for range, uncertainty, and non-identical market constraints, confirming Beta-Binomial readiness even though downstream guardrails remain conditional.

## Parameter Estimation Results
All ranges below come directly from `PARAMETER_ESTIMATION_RESULTS.csv` (snapshot window 2026-03-09T03:50–03:51 UTC, sample sizes noted) and reflect the low-confidence interim values available in this run.
- `liquidity_threshold`: 0.0 (all 30 rows reported zero liquidity; interim fallback pending order-book depth).
- `volume_threshold`: 87.8–308.95 contracts per snapshot (Q40–Q85 band, 30 snapshots, volume-only gating due to zero liquidity).
- `minimum_temporal_snapshots_per_contract`: 3.0–5.0 (conservative floor, 30 rows, only one observed snapshot; used to set the temporal depth requirement).
- `look_ahead_cutoff_window_before_settlement`: 5.0–30.0 minutes (no settlement timestamps in artifacts, 0 sample size for settlement-specific metrics).
- `execution_simulation_trade_size_assumptions`: 1.13–5.65 contracts per slice (1%–5% of median volume=113.00, 30 entries, proxy sizing model).
- `strategy_entry_threshold`: 0.00061–0.001 posterior-minus-market probability (n=40 rows; tiny positive-edge tail, low confidence).
- `strategy_exit_threshold`: 0.0–0.0005 (reversion-focused band around zero edge, n=40 rows, derived from sparse dispersion).
- `signal_persistence_threshold`: 2.0–3.0 consecutive snapshots (n=30; no multi-snapshot sequences, so this is a conservative floor).
- `settlement_convergence_exclusion_window`: 2.0–10.0 minutes before settlement (0 settlement rows, interim exclusion range until convergence data arrives).

## Contract Universe Quality
- Optimized universe (`optimized_contract_universe.json`, `contract_universe_report.md`) selected 30 contracts from 40 candidates using deterministic filters on status, liquidity, volume, `updated_time`, and ticker; output fields include `market_ticker`, `market_title`, `liquidity`, `volume`, and `event_category`.
- Category mix: ATP 3, NBA 24, NCAAMB 1, UCL 1, UFC 1; all 30 selected contracts reported `liquidity = 0`, so ranking relied on volume/recency.
- Final recommendation is **CONDITIONAL_GO** because the absence of nonzero liquidity and the narrow category mix keeps depth confidence low until richer snapshots become available.

## Market Depth Results
- Temporal depth validation (TEMPORAL_DEPTH_REPORT.md) shows each of the 30 optimized contracts contributing exactly one snapshot (distribution {1: 30}); the guardrail requiring >=3 increasing timestamps per contract is therefore **FAILED**, and no beta-binomial updates can rely on intraday persistence yet.
- Four additional snapshot passes spaced ≥5 seconds were scheduled but produced no new `(market_ticker, timestamp)` rows; `market_history_timeseries.csv` remained unchanged, so the guardrail still reports 0 contracts meeting the requirement.
- The current mitigation plan is to re-ingest at least two additional intraday snapshots per optimized contract and rerun the depth validation once the expanded market history exists, keeping the validated schema for `price_yes`, `price_no`, `volume`, and `liquidity`.

## Posterior Integrity Validation
- Posterior validation (posterior_validation_report.md) recorded a **PASS** across range, uncertainty, non-null model source, and non-identical-to-market rules, with 30 matched rows and zero nulls or out-of-range probabilities.
- Look-ahead bias validation (LOOKAHEAD_BIAS_VALIDATION_REPORT.md) enforced a 15-minute cutoff inside the 5.0–30.0 policy band; 21/30 rows had resolved settlement timestamps, leaving 9 contracts excluded and resulting in slim train/eval splits (20/1). The guardrail remains **CONDITIONAL_GO** because coverage is insufficient.

## Strategy Testing Results
- Execution simulation (execution_simulation_results.csv) ran the Edge Threshold, Top-K Ranking, Posterior Confidence Weighting, and Mean Reversion approaches for 30 contracts; slice assumptions were bounded at 1–5% of median volume, and realized edges exhibited switches between large positive wins and matching losses (filled contracts per trade varied between ~10 and 20).
- Strategy backtests (strategy_backtest_results.csv, strategy_comparison_report.md, PRISM_STRATEGY_RESEARCH_REPORT.md) show the Top-K Ranking strategy leading the pack (30 trades, hit rate 0.4667, avg realized edge ~0.326, Sharpe proxy ~3.45, total PnL ~18.4k) closely followed by Edge Threshold. Posterior Confidence Weighting lagged in all metrics, and Mean Reversion produced strongly negative results.
- Critical limitations: outcomes are proxy-based (`posterior_probability >= 0.5`) with **0/30** settlement joins, temporal depth is 1 snapshot/contract, and sample sizes are 16–30 trades, so none of the strategy metrics can claim statistical significance. The final stage decision remains **CONDITIONAL_GO** until settlement linkage, temporal depth, and uncertainty reporting are remediated.

## Stage Failure Explanation
1. **M4 Signal Alignment (kalshi-signal/STAGE_FAILURE_ANALYSIS.md)**: Although 30 contracts aligned, the guardrail for ≥5 timestamps/contract failed (observed=1), so the stage-level sufficiency verdict stayed **CONDITIONAL_GO** and prevented Beta-Binomial updates from advancing.
2. **Temporal Depth Guardrail (kalshi-market/STAGE_FAILURE_ANALYSIS.md)**: The depth validation recorded {1: 30} snapshots per optimized contract, and repeated ingest attempts produced no additional rows; the recommendation is to collect ≥3 strictly increasing timestamps per contract before rerunning the guardrail.
3. **Volume Constraint (kalshi-data/STAGE_FAILURE_ANALYSIS.md)**: With the volume band at [87.8, 308.95], only 13/30 contracts passed, yielding a **CONDITIONAL_GO** and signaling the need to broaden history or recalibrate quantiles.
4. **Look-ahead / Settlement Coverage (prism-data/STAGE_FAILURE_ANALYSIS.md)**: 9/30 contracts lacked settlement timestamps, shrinking the guarded dataset; the guardrail requires refreshed settlement metadata to recover excluded contracts and stabilize evaluation splits.
5. **Strategy Stage (prism-backtesting/STAGE_FAILURE_ANALYSIS.md)**: Settlement joins remain empty, temporal depth stays at one snapshot, and strategy trade counts are limited, so the stage cannot defend statistically significant returns; remediation must involve settlement-labeled outcomes, adequate depth, and execution realism before a GO is reconsidered.

**Signal Discovery Status:** Given these guardrail failures and proxy-based strategy metrics, the pipeline currently **does not support meaningful signal discovery** until additional depth, settlement linkage, and model uncertainty artifacts arrive.
