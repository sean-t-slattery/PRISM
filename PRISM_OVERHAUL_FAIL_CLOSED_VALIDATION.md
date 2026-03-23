# PRISM_OVERHAUL_FAIL_CLOSED_VALIDATION

Validated fail-closed cases:
- missing auth -> structured blocked summary (`prism-overhaul-demo-20260323T0025Z`)
- missing posterior artifact -> execution blocked in unit test
- missing decision_artifact_id -> execution blocked in code path and connector
- NO_TRADE decision -> execution skipped
