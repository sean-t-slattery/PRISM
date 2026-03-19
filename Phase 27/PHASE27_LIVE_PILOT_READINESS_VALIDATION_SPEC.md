# PHASE27_LIVE_PILOT_READINESS_VALIDATION_SPEC

## Objective
Execute a repeatable, fail-closed readiness validation for restricted live-pilot readiness review.

## Canonical checker
- `scripts/phase27/check_restricted_pilot_readiness.py`

## Required check families
- strategy whitelist integrity
- market/context whitelist integrity
- persistent state health
- accounting reconciliation
- monitor health
- lifecycle health
- dashboard health
- anomaly closure status
- packet completeness
- preapproval gate completeness

## Fail-closed rule
If any required artifact is missing, decision must be `FAIL_CLOSED`.
