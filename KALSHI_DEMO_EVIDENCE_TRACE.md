# KALSHI_DEMO_EVIDENCE_TRACE

## Lifecycle investigation baseline
- prior bounded write artifact:
  - `runs/kalshi-demo-write-validate-20260319T2050Z/kalshi_demo_write_validation/write_validation.json`

## Hypothesis and contract reconciliation
- `KALSHI_DEMO_LIFECYCLE_HYPOTHESIS_MATRIX.md`
- `KALSHI_DEMO_LIFECYCLE_CONTRACT_RECONCILIATION.md`
- `KALSHI_DEMO_ORDER_ENDPOINT_COMPARISON_TABLE.csv`
- official source: `https://docs.kalshi.com/openapi.yaml`

## Identifier/path audit and instrumentation
- `KALSHI_DEMO_IDENTIFIER_AND_PATH_AUDIT.md`
- updated connector:
  - cancel path corrected to `DELETE /portfolio/orders/{order_id}`
  - added `decrease_order` and `get_historical_orders`
- updated harness capture in `run_demo_write_validation.py`

## Read-surface/timing investigation
- `KALSHI_DEMO_LIFECYCLE_READ_SURFACE_RESULTS.md`
- artifact:
  - `runs/kalshi-demo-lifecycle-readprobe-20260319T2100Z/kalshi_demo_lifecycle_readprobe/readprobe.json`

## Minimal diagnostic interaction
- `KALSHI_DEMO_LIFECYCLE_DIAGNOSTIC_ACTION_RESULTS.md`
- artifact:
  - `runs/kalshi-demo-lifecycle-diagnostic-20260319T2100Z/kalshi_demo_lifecycle_diagnostic/diagnostic_action.json`

## Local-state coherence
- `KALSHI_DEMO_LOCAL_STATE_COHERENCE_NOTE.md`

## Safety/boundary checks preserved
- auth preflight pass:
  - `runs/kalshi-demo-auth-20260319T2042Z/kalshi_demo_auth/auth_verification.json`
- write gate negative tests:
  - `runs/kalshi-demo-write-gate-neg-20260319T2043Z/kalshi_demo_write_gate_negative/negative_tests.json`
- default-off gate recheck:
  - `runs/kalshi-demo-writegate-20260319T2053Z/kalshi_demo_write_gate/write_gate_result.json`
