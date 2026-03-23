# PRISM_OVERHAUL_EXECUTION_BYPASS_AUDIT

Bypass audit result for the active code surface:
- `KalshiRestClient.create_order` is the only supported order-launch method.
- `create_order` now blocks if `decision_artifact_id` is missing.
- Repo-scan test confirms the only active caller of `create_order` is:
  - `scripts/run_prism_driven_demo_validation.py`
  - plus the connector unit test.

Residual caution:
- `_request_json` still supports arbitrary verbs internally, so future code could misuse it if governance regresses.
- But in the current active code surface inspected by tests, no alternate heuristic launch path remains.
