# Phase 17 Strategy Failure-Mode Panel Spec

## Failure modes
- LOW_ESS
- WIDE_CI
- HIGH_VARIANCE

## Classification policy
- WIDE_CI: ci90_width_normapprox > 0.0004
- LOW_ESS: effective_sample_size < 3000
- HIGH_VARIANCE: posterior_variance > 1e-7

## Endpoint
- `/api/observability` -> `failure_mode_attribution`

## Output usage
Supports correction actions and prioritization in research queue.
