# KALSHI_DEMO_CANONICAL_INPUT_INDEX

## Canonical code inputs
- `src/prism_kalshi_live/connectors/kalshi_rest.py`
- `src/prism_kalshi_live/connectors/kalshi_ws.py`
- `src/prism_director/live_kalshi/workflow.py`
- `src/prism_director/workflows/registry.py`
- `scripts/run_live_kalshi_prism_test.py`
- `scripts/run_kalshi_market_discovery.py`

## Canonical doc/runbook inputs
- `docs/LIVE_KALSHI_WORKFLOW.md`
- `docs/kalshi/runbooks/KALSHI_AUTH_REBIND_RUNBOOK.md`

## Canonical test inputs
- `tests/test_live_kalshi_workflow.py`
- `tests/test_kalshi_live_connector.py`
- `tests/test_live_mode_integration_mocked_connector.py`

## Canonical runtime env for this pass
- `KALSHI_ENV=demo`
- `KALSHI_DEMO_API_ROOT=https://demo-api.kalshi.co/trade-api/v2`
- `KALSHI_DEMO_API_KEY_ID` (provided)
- `KALSHI_DEMO_PRIVATE_KEY_PATH` (local untracked key path)
