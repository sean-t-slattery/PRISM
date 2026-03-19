# KALSHI_DEMO_EVIDENCE_TRACE

## Preflight safety
- Auth preflight pass:
  - `runs/kalshi-demo-auth-20260319T2042Z/kalshi_demo_auth/auth_verification.json`
- Tracked-file secret scan clear:
  - `KALSHI_DEMO_SECRET_SCAN_RESULTS.md`

## Gate integrity
- Gate audit:
  - `KALSHI_DEMO_WRITE_GATE_AUDIT.md`
- Negative-path results:
  - `runs/kalshi-demo-write-gate-neg-20260319T2043Z/kalshi_demo_write_gate_negative/negative_tests.json`
- Default-off recheck:
  - `runs/kalshi-demo-writegate-20260319T2053Z/kalshi_demo_write_gate/write_gate_result.json`
  - `KALSHI_DEMO_WRITE_GATE_RECHECK_NOTE.md`

## Bounded write execution
- Market selection:
  - `KALSHI_DEMO_MARKET_SELECTION_NOTE.md`
- Order plan:
  - `KALSHI_DEMO_WRITE_ORDER_PLAN.md`
- Execution artifact:
  - `runs/kalshi-demo-write-validate-20260319T2050Z/kalshi_demo_write_validation/write_validation.json`

## Lifecycle and cleanup observation
- `KALSHI_DEMO_ORDER_LIFECYCLE_RESULTS.md`
- `KALSHI_DEMO_ORDER_CLEANUP_NOTE.md`

## Workflow/state coherence
- Read-only rerun post-write:
  - `runs/kalshi-demo-readonly-20260319T2051Z/kalshi_demo_read_only/read_only_smoke.json`
- Integrated workflow artifact set:
  - `runs/20260319T195909Z/live_kalshi/`
- Note:
  - `KALSHI_DEMO_WRITE_WORKFLOW_REVALIDATION_NOTE.md`
