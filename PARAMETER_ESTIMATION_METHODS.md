# Parameter Estimation Methods

This document captures reproducible estimation frameworks for key timing, liquidity, and signal stabilization parameters used in Kalshi contract processing. Each parameter is defined through a structured approach that integrates distributional insight, stochastic replication, and sensitivity planning, backed by explicit data sources and formulas so subsequent researchers can recreate or adjust the ranges without resorting to hard-coded constants.

---

## 1. Liquidity Threshold

**Distribution analysis**: Characterize the empirical distribution of top-of-book depth (sum of sizes at best bid/ask levels) normalized by realized trade size over a rolling window (e.g., 5–20 days). Plot the density of the depth-to-trade-size ratio to identify percentiles where execution slippage begins to escalate.

**Simulation / bootstrap**: Bootstrap historical order-book snapshots (sampled at trade times) to generate pseudo-trades, then simulate execution costs for slice sizes drawn from the historical trade-size distribution. Track which percentile of depth is required to keep simulated slippage below target levels.

**Sensitivity analysis plan**: Sweep the chosen percentile (e.g., 60th–95th) of the depth distribution and recalculate expected slippage from the bootstrap to understand sensitivity to the liquidity threshold. Evaluate the stress response when market depth deteriorates (e.g., during high volatility periods) by conditioning on high-VIX or wide-spread days.

**Reproducibility steps**:
1. **Data sources**: Order book feeds (best bid/ask depth) and trade tape for the contract from the Kalshi data lake.
2. **Formulas**: `depth_ratio = (depth_at_top / typical_trade_size)` and `sim_slippage = (executed_price - mid_price) / mid_price` per bootstrap run.
3. **Procedure**: Compute the depth ratio distribution, select the percentile that maintains acceptable simulated slippage, and document the lookup table for different volatility regimes.
4. **Output logic**: ``liquidity_threshold = NonDecreasingFunction(segment_volatility_quantile)``, not a fixed number.

---

## 2. Volume Threshold

**Distribution analysis**: Use the distribution of daily volume per contract (e.g., sum of traded notional) and identify the narrow range covering the central 60–90 percentile. Incorporate seasonality by decomposing volume series (weekly/seasonal) and analyzing residuals.

**Simulation / bootstrap**: Apply a block bootstrap of daily volume (resampling contiguous weeks) to model volume variability, then simulate the resulting sampling density to ensure observations remain representative within the selected threshold.

**Sensitivity analysis plan**: Adjust the volume threshold by +/- X% (e.g., range derived from historical standard deviation) and observe impacts on sample representativeness and noise. Monitor how lower bounds affect signal detection in low-liquidity windows.

**Reproducibility steps**:
1. **Data sources**: Historical trade logs and exchange volume aggregations for each contract.
2. **Formulas**: ``volume_percentile = quantile(volume_series, p)`` and ``threshold_range = [quantile(p_low), quantile(p_high)]`` where p values are documented (e.g., 0.4–0.85).
3. **Procedure**: Capture seasonally adjusted volumes, bootstrap weekly blocks, compare simulation outputs to the central distribution range, and select the band that ensures balanced exposure to thin and thick periods.
4. **Output logic**: ``volume_threshold_range = function(seasonal_factor, percentile_band)`` rather than a fixed point.

---

## 3. Minimum Temporal Snapshots per Contract

**Distribution analysis**: Analyze the distribution of inter-snapshot durations (time between recorded states) and the convergence of key statistics (mean, variance) as snapshot counts increase. Determine the point where additional snapshots yield diminishing variance reduction.

**Simulation / bootstrap**: Perform a bootstrap over historical snapshot sequences by drawing blocks (e.g., 10-second slices) and calculating the estimator variance for a given number of snapshots. Use Monte Carlo resampling to observe how estimator bias/variance evolves with snapshot count.

**Sensitivity analysis plan**: Create curves of estimator error versus snapshot count under different volatility regimes. Identify the knee point where further snapshots yield marginal improvement, then choose a minimum snapshot count that keeps error within a specified multiplier of the asymptotic minimum.

**Reproducibility steps**:
1. **Data sources**: Time-stamped snapshots of contract states (price, depth, fills) from trading infrastructure logs.
2. **Formulas**: ``estimator_error(n) = sqrt(Var(bootstrap_estimate(n)))`` and ``delta_error = estimator_error(n) - estimator_error(n-1)`` to detect convergence.
3. **Procedure**: For each contract, bootstrap `n` snapshot sequences, compute estimator error, and record the slowest-contract knee point for baseline guidance.
4. **Output logic**: ``min_snapshots = function(volatility_regime, error_tolerance)``, not a fixed integer.

---

## 4. Look-Ahead Cutoff Window Before Settlement

**Distribution analysis**: Examine the distribution of time-to-settlement and the historical impact of late-arriving trades on final settlement price. Identify the window prior to settlement after which trades contribute minimally to settlement convergence.

**Simulation / bootstrap**: Simulate settlement processes by randomly withholding last `k` minutes of data (bootstrap by sampling multiple trailing windows) to measure incremental change in settlement price as `k` increases.

**Sensitivity analysis plan**: Vary `k` (the look-ahead window duration) across quantiles of the `time-to-settlement` distribution to observe settlement drift. Document robustness by checking how the window influences final price variance.

**Reproducibility steps**:
1. **Data sources**: Settlement records, time-stamped transaction data, and final settlement prices.
2. **Formulas**: ``settlement_influence(k) = abs(final_price_with_k - final_price_full)`` and ``influence_rate = settlement_influence(k) / settlement_variance``.
3. **Procedure**: For each contract and day, compute `settlement_influence(k)` across bootstrap draws, select window `k` where marginal influence is below a configurable percentile (e.g., 20th of influence distribution), and log the corresponding percentile band.
4. **Output logic**: ``look_ahead_cutoff = function(volatility_quantile, influence_percentile)``, not a hard cutoff.

---

## 5. Execution Simulation Trade Size Assumptions

**Distribution analysis**: Study the distribution of historical executed trade sizes and their associated market impact, segmented by time-of-day and volatility regime. Fit a log-normal or mixture distribution to inform plausible slice sizes.

**Simulation / bootstrap**: Run execution simulations where simulated orders are sliced into sizes drawn from the fitted distribution; evaluate realized execution cost across scenarios. Bootstrapping over historical sequences ensures robustness across different liquidity regimes.

**Sensitivity analysis plan**: Vary the mean and variance parameters of the trade-size distribution (within their confidence intervals) and observe how execution cost metrics change. This reveals whether costs are dominated by size extremes or average behavior.

**Reproducibility steps**:
1. **Data sources**: Trade blotters, fill records, and exchange impact metrics.
2. **Formulas**: ``size_distribution = fit_log_normal(trade_size_series)`` and ``sim_cost = sum(size_i * impact_function(size_i))`` per simulated trajectory.
3. **Procedure**: Fit the distribution per contract, generate execution simulations under different parameter draws, and document recommended slice-size range as a function of the desired confidence interval (e.g., central 80% of the fitted distribution's mass).
4. **Output logic**: ``execution_trade_size = distribution_sample(mean_range, variance_range)``, not a fixed value.

---

## 6. Strategy Entry Threshold

**Distribution analysis**: Map the distribution of the entry signal metric (e.g., probability score, signal strength) over historical deployments. Determine baseline noise by sampling windows without actual entries to identify a threshold that separates noise from realized moves.

**Simulation / bootstrap**: Bootstrap signal sequences, injecting synthetic moves at varying magnitudes, to test how entry thresholds impact hit rates. Use forward simulation to quantify performance above each hypothetical threshold.

**Sensitivity analysis plan**: Incrementally adjust the candidate entry threshold and measure resulting changes in entry count, win rate, and drawdown. Establish which thresholds keep performance within acceptable variance.

**Reproducibility steps**:
1. **Data sources**: Signal logs, label data indicating whether a signal historically led to a directional move, relevant market features.
2. **Formulas**: ``entry_threshold = quantile(signal_distribution, q)`` and ``entry_quality = mean(return | signal > threshold)``.
3. **Procedure**: Document the quantile mapping between `q` and `entry_quality`, bootstrap to obtain confidence intervals, and provide recommendation ranges (e.g., quantiles where entry_quality crosses a baseline performance target).
4. **Output logic**: ``entry_threshold_range = quantile_slot(q_low, q_high)``, not a single number.

---

## 7. Strategy Exit Threshold

**Distribution analysis**: Analyze the distribution of exit-trigger indicators (profit targets, signal decay metrics) and the realized distribution of outcomes following active trades. Identify quantile ranges where exit decisions yield stable profitability.

**Simulation / bootstrap**: Resample historical trades with replacement to simulate exit decisions across varying thresholds. Measure downstream effects like drawdown recovery time and average return per trade.

**Sensitivity analysis plan**: For each candidate exit threshold, simulate portfolio performance to detect threshold zones where profitability swings rapidly. Report the slope of performance metrics with respect to threshold shifts.

**Reproducibility steps**:
1. **Data sources**: Trade lifecycle records, PnL time series, and exit signal history.
2. **Formulas**: ``exit_metric = max_return_since_entry`` or similar, and ``exit_quality = performance_metric(exit_metric > threshold)``.
3. **Procedure**: For each contract, bootstrap exit events to create a distribution of exit_metric, compute performance metrics across thresholds, and document the quantile range where exit_quality meets governance constraints.
4. **Output logic**: ``exit_threshold_range = quantile_slot(p_low, p_high)``, enabling reproducibility.

---

## 8. Signal Persistence Threshold

**Distribution analysis**: Measure how long candidate signals persist above a baseline level (e.g., probability > 0.5). Construct the survival function of persistence durations and identify the tail where signal persistence correlates with profitable moves.

**Simulation / bootstrap**: Simulate signal sequences by resampling contiguous persistence blocks, then examine how performance metrics vary as the minimum required duration increases. Bootstrap over different regimes to capture variability.

**Sensitivity analysis plan**: Sweep minimum persistence requirements, monitoring both the number of usable signals and the aggregated return profile. Record breaking points where performance degrades sharply.

**Reproducibility steps**:
1. **Data sources**: Time-series signal streams, annotated outcomes.
2. **Formulas**: ``persistence = consecutive_duration(signal >= signal_baseline)`` and ``persistence_threshold = quantile(persistence, q)``.
3. **Procedure**: Estimate the survival distribution, define candidate thresholds (e.g., range between 25th and 75th percentile), bootstrap to obtain confidence intervals, and document how each threshold impacts exposure.
4. **Output logic**: ``signal_persistence_threshold = function(signal_baseline, quantile_band)``, not a single constant.

---

## 9. Settlement Convergence Exclusion Window

**Distribution analysis**: Evaluate the distribution of price convergence (difference between active contract price and settlement price) across time relative to settlement. Determine the time window where convergence residuals become negligible.

**Simulation / bootstrap**: Generate bootstrap samples of post-convergence windows by randomly selecting settlement days and withholding data segments near settlement to check the variance reduction when those segments are excluded.

**Sensitivity analysis plan**: Adjust the exclusion window length and track how the mean squared error (with respect to settlement price) changes. Identify where increasing exclusion yields diminishing returns.

**Reproducibility steps**:
1. **Data sources**: Settlement prices, high-resolution intraday pricing around settlement.
2. **Formulas**: ``convergence_gap(t) = |current_price(t) - settlement_price|`` and ``mse_exclusion(w) = mean(convergence_gap(t)^2 | t not in window_w)``.
3. **Procedure**: For each candidate window width, compute the MSE excluding that window via bootstrap, document the percentile of data removed, and specify the recommended range of widths tied to volatility quantiles.
4. **Output logic**: ``settlement_exclusion_window = function(volatility_quantile, mse_target)``, not a fixed-time span.

---

## Governance and Audit Notes
- Track each parameter's source data and formulas in versioned notebooks or documentation.
- Log simulation seeds, bootstrap sample IDs, and the percentile bands used so that future researchers can replicate the exact workflow.
- Update this document with new data sources or methodological shifts.
