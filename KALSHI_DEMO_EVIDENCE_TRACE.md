# KALSHI_DEMO_EVIDENCE_TRACE

## Preflight safety
- Auth preflight pass:
  - `runs/kalshi-demo-auth-20260319T2124Z/kalshi_demo_auth/auth_verification.json`
- Tracked-file secret scan clear (no private key blocks in tracked files).

## Gate integrity
- Gate audit:
  - `KALSHI_DEMO_CORRECTED_RERUN_GATE_AUDIT.md`
- Negative-path evidence:
  - `runs/kalshi-demo-write-gate-neg-20260319T2124Z/kalshi_demo_write_gate_negative/negative_tests.json`
- Default-off post-run gate check:
  - `runs/kalshi-demo-writegate-20260319T2127Z/kalshi_demo_write_gate/write_gate_result.json`

## Corrected bounded rerun trade cycle
- Run artifact:
  - `runs/kalshi-demo-corrected-rerun-20260319T2126Z/kalshi_demo_corrected_trade_cycle/trade_cycle.json`
- Buy submission result:
  - `KALSHI_DEMO_CORRECTED_RERUN_BUY_RESULTS.md`
- Sell-to-flatten result:
  - `KALSHI_DEMO_CORRECTED_RERUN_SELL_RESULTS.md`
- Lifecycle + final position notes:
  - `KALSHI_DEMO_CORRECTED_RERUN_LIFECYCLE_RESULTS.md`
  - `KALSHI_DEMO_CORRECTED_RERUN_FINAL_POSITION_NOTE.md`

## Post-rerun read-only integrity
- `runs/kalshi-demo-readonly-20260319T2127Z/kalshi_demo_read_only/read_only_smoke.json`

## Investigation context preserved
- lifecycle hypothesis/contract artifacts from prior investigation remain canonical context:
  - `KALSHI_DEMO_LIFECYCLE_HYPOTHESIS_MATRIX.md`
  - `KALSHI_DEMO_LIFECYCLE_CONTRACT_RECONCILIATION.md`
  - `KALSHI_DEMO_ORDER_ENDPOINT_COMPARISON_TABLE.csv`
