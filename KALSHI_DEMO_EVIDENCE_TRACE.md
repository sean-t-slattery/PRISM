# KALSHI_DEMO_EVIDENCE_TRACE

## Code + tests
- `src/prism_kalshi_live/connectors/kalshi_rest.py`
- `tests/test_kalshi_demo_auth_signing.py`
- Kalshi workflow test suites under `tests/test_live_*` and `tests/test_kalshi_live_connector.py`

## Runtime checks
- Auth probe:
  - `runs/kalshi-demo-auth-20260319T1930Z/kalshi_demo_auth/auth_verification.json`
- Read-only smoke:
  - `runs/kalshi-demo-readonly-20260319T1930Z/kalshi_demo_read_only/read_only_smoke.json`
- Write-gate prepared check:
  - `runs/kalshi-demo-writegate-20260319T1931Z/kalshi_demo_write_gate/write_gate_result.json`

## Endpoints exercised in this pass
- `GET /portfolio/balance`
- `GET /markets`
- `GET /markets/<market>/orderbook`
