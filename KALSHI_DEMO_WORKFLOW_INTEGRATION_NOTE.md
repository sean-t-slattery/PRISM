# KALSHI_DEMO_WORKFLOW_INTEGRATION_NOTE

## Integration changes
- `scripts/run_live_kalshi_prism_test.py` now fail-closes live connector mode unless `KALSHI_ENV=demo`.
- `scripts/run_kalshi_market_discovery.py` now requires demo env vars and readable demo private key path.
- `src/prism_kalshi_live/connectors/kalshi_rest.py` now provides demo/prod selection and proper signing.

## Environment / boundary matrix
| mode | env requirement | venue writes | status |
|---|---|---|---|
| mock | none | disabled | default-safe |
| live-read-only-demo | `KALSHI_ENV=demo` + demo credentials | disabled by workflow intent | enabled with constraints |
| write-capable-demo | explicit gate + token + execute flag | blocked by default | prepared-not-executed |
| production | `KALSHI_ENV=prod` + prod credentials | out of scope in this pass | forbidden in this pass |

## Workflow claim boundary
A working one-off script is not treated as full PRISM integration. Integration claim is limited to wiring, boundary controls, and verified smoke surfaces in this pass.
