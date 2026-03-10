# MONITORING_METRIC.md

## Purpose
Primary fast-check metric for PRISM vs Kalshi alignment quality and signal structure.

## Primary Metric: SNER (Signal-to-Noise Edge Ratio)
Let:
- `p_prism` = PRISM posterior probability
- `p_market` = Kalshi implied probability
- `Δp = p_prism - p_market`

Define:
- `mean_edge = mean(Δp)`
- `edge_sd = sd(Δp)`
- `SNER = |mean_edge| / edge_sd`

## Statistical Version
- `SE = edge_sd / sqrt(n)`
- `SNER_SE = mean_edge / SE`

## Preconditions (hard)
Do not compute SNER unless all pass:
- non-empty aligned comparison set (`n > 0`)
- no NaN in required fields
- probabilities within `[0,1]`
- timestamps present and comparable
- event mapping valid

If any fail:
- set metric status `INVALID`
- block analytic claims
- route failure to earliest upstream stage

## Economic Edge Filter
Signal is operationally interesting only if:
- `SNER` is sufficiently high, and
- `|mean_edge| > δ`

Default `δ` guidance:
- loose: `0.02`
- stricter review: `0.03–0.05`

## Screening Thresholds
Operational (SNER):
- `< 0.5`: mostly noise
- `0.5–<1.0`: weak
- `1.0–<2.0`: promising
- `2.0–<3.0`: strong
- `>=3.0`: high-priority

Statistical (|SNER_SE|):
- `<1.96`: not notable
- `>=1.96`: notable
- `>=2.58`: stronger

## Required Checkpoint Fields
- run_id
- timestamp
- stage
- valid_contracts (`n`)
- mean_edge
- edge_sd
- SNER
- SNER_SE
- economic_edge_threshold
- count_above_threshold
- nan_count
- data_validity
- decision

## Final Rule
SNER is a screening metric, not final proof of tradeability.
Tradeability requires persistence, reproducibility, strategy tests, and risk analysis.