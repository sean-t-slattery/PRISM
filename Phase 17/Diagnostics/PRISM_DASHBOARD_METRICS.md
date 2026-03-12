# PRISM Dashboard Metric Dictionary

This document mirrors the dashboard metric dictionary exposed at `/api/metric_dictionary`.

## Core metrics

| Metric | Definition | Formula / derivation | Typical use in dashboard |
|---|---|---|---|
| `posterior_mean` | Final posterior mean probability for the selected experiment. | `alpha_last / (alpha_last + beta_last)` | Compare final belief level across windows / weighting / dependence settings. |
| `posterior_variance` | Final posterior variance of the probability estimate. | `(alpha_last * beta_last) / ((alpha_last + beta_last)^2 * (alpha_last + beta_last + 1))` | Detect when apparently strong posterior means are still uncertainty-sensitive. |
| `ci90_width_normapprox` | Approximate 90% interval width using a normal approximation. | `2 * 1.645 * sqrt(posterior_variance)` | Quick review-width proxy for confidence tightness. |
| `effective_sample_size` | Dependence-adjusted sample size proxy. | Adapter / dependence-mode specific ESS estimate from analysis tables. | Review how much confidence comes from raw count versus dependence adjustment. |
| `trade_count` | Number of reconstructed trades used by the experiment. | Count of trade events in chosen window. | Scale / support sanity check. |
| `events_processed` | Upstream raw event count processed for the run. | Count of market records handled before final experiment aggregation. | Data volume / adapter workload sanity check. |

## Interpretation notes

- The dashboard is a **desk review** tool, not a claim engine.
- `ci90_width_normapprox` is intentionally lightweight and should be interpreted as a quick review proxy, not a paper-grade interval replacement.
- `effective_sample_size` is the key observability quantity for checking whether confidence gains survive dependence correction.
- High `posterior_mean` with low ESS should be reviewed more skeptically than high `posterior_mean` with strong ESS support.

## Data sources

The dashboard loads these analysis tables:

- `results/<campaign>/analysis/global_experiment_table.csv`
- `results/<campaign>/analysis/posterior_metrics.csv`
- `results/<campaign>/analysis/evidence_statistics.csv`

Per-experiment detail comes from:

- `results/<campaign>/<experiment_id>/summary.json`
- `results/<campaign>/<experiment_id>/artifact_hashes.json`
