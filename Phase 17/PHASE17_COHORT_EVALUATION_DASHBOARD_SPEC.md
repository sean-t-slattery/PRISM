# Phase 17 Cohort Evaluation Dashboard Spec

## Cohort dimensions
- aligned: dependence_method == EFFECTIVE_N_STAR
- non-aligned: all other dependence methods
- YES/NO split from posterior_mean threshold 0.5
- contract-price buckets from posterior_mean ranges
- market-family proxy from window_length_min
- small-cap feasibility from trade_count threshold

## Endpoint
- `/api/cohorts`

## Decision utility
- identifies whether quality is concentrated in a narrow cohort
- highlights whether confidence is broad-based or fragile
