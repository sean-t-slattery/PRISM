# KALSHI_DEMO_BASELINE_AUDIT

## Scope
Repo-wide baseline inspection of Kalshi integration components prior to demo pass changes.

## Canonical integration surfaces inspected
- Connectors: `src/prism_kalshi_live/connectors/*`
- Director live workflow: `src/prism_director/live_kalshi/workflow.py`
- Workflow registry: `src/prism_director/workflows/registry.py`
- Discovery workflow: `src/prism_director/market_discovery/workflow.py`
- Scripts: `scripts/run_live_kalshi_prism_test.py`, `scripts/run_kalshi_market_discovery.py`, `scripts/kalshi/*`
- Docs/runbooks: `docs/LIVE_KALSHI_WORKFLOW.md`, `docs/kalshi/runbooks/*`
- Tests: `tests/test_live_kalshi_workflow.py`, `tests/test_kalshi_live_connector.py`, related suites.

## Baseline findings
### Proven
- Mock-first live workflow existed and enforced router/schema isolation.
- Read-only polling fallback existed for trades/orderbook retrieval.
- Existing runbooks acknowledged private-key-based auth model.

### Partially proven / weak
- Prior REST auth path used placeholder headers and did not enforce required Kalshi signed header contract.
- Demo vs production boundary relied mostly on generic `KALSHI_BASE_URL`; explicit `KALSHI_ENV=demo` guard was inconsistent.

### Dangerous coupling found
- `scripts/run_kalshi_market_discovery.py` hardcoded `/secrets/kalshi_private_key.pem` assumption.
- Prior connector default base URL pointed production host unless overridden.

## Baseline risk
- Demo integration could be misconfigured to prod endpoint if environment discipline was weak.
- Placeholder auth header mode could produce false confidence.
