# PRISM_OVERHAUL_REMAINING_LAUNCH_PATH_AUDIT

## Enumerated launch-capable entrypoints (current repo surface)

1. `scripts/run_prism_driven_demo_validation.py`
- discovers candidates
- builds PRISM decision artifacts
- executes through `KalshiRestClient.create_order` when `--execute`

2. `src/prism_kalshi_live/connectors/kalshi_rest.py`
- transport with write endpoints (`create_order`, `cancel_order`, `decrease_order`)
- not an entrypoint by itself; callable by scripts

## Classification

| path | classification | note |
|---|---|---|
| `scripts/run_prism_driven_demo_validation.py` | converted to PRISM authority | trade execution path requires posterior + decision artifact |
| `kalshi_rest.py` write methods | infrastructure surface | hard-blocked on missing `decision_artifact_id` |
| legacy names (`run_unrestricted_demo_ladder.py`, `run_demo_websocket_fill_cycle.py`) | out-of-scope / not present in active repo surface | only referenced in docs |

## Evidence
- `grep -RIn "create_order(" src scripts tests`
- `tests/test_prism_execution_bypass_audit.py`
