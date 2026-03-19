# KALSHI_DEMO_WORKFLOW_INTEGRATION_NOTE

## Integration status
Demo environment is integrated into PRISM workflow with explicit boundary controls.

## Enforced boundaries
- `KALSHI_ENV=demo` is required for live connector mode in this pass.
- Demo credentials use `KALSHI_DEMO_*` variable namespace.
- Production endpoint/credential path remains out of scope.
- Write-capable behavior remains fail-closed and off by default.

## Coherent PRISM workflow evidence
- Live-demo workflow run (no writes):
  - `runs/20260319T195909Z/live_kalshi/`
- Read-only endpoint validation:
  - `runs/kalshi-demo-readonly-20260319T2000Z/kalshi_demo_read_only/read_only_smoke.json`

## Environment/boundary matrix
| mode | environment | write capability | state |
|---|---|---|---|
| mock | any | disabled | safe default |
| live demo read-only | `KALSHI_ENV=demo` + demo creds | disabled by design | enabled |
| live demo write-capable | explicit gate + token + execute | blocked by default | prepared-not-executed |
| production | `KALSHI_ENV=prod` | out of scope | forbidden in this pass |
