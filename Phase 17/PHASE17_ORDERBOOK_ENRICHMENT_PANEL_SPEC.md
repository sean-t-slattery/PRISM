# Phase 17 Orderbook Enrichment Panel Spec

## Included sub-panels
- spread context (proxy buckets)
- slippage estimate (bps proxy)
- liquidity filters (pass/fail)
- execution feasibility (feasible/not-feasible)

## Data basis
- canonical global experiment table fields
- policy thresholds documented in backend endpoint

## Endpoint
- `/api/observability` -> `orderbook_enrichment`

## Intent
Surface execution realism diagnostics for paper desk decisions.
