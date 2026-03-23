# PRISM_OVERHAUL_EXECUTION_BYPASS_AUDIT

High-risk bypass surfaces identified:
- `src/prism_kalshi_live/connectors/kalshi_rest.py::create_order`
- direct `_request_json(..., method='POST'|'DELETE')`
- legacy heuristic execution entrypoints outside the new PRISM-driven validation path

Mitigations added in this pass:
- `KalshiRestClient.create_order` now blocks if `decision_artifact_id` is missing (default on).
- new validation path refuses execution without `posterior` + `decision_artifact_id`.

Residual bypass blocker:
- old heuristic scripts still exist and were not fully deleted/rewired in this pass.
