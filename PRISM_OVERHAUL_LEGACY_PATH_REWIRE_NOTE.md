# PRISM_OVERHAUL_LEGACY_PATH_REWIRE_NOTE

Legacy heuristic authority closeout actions in this completion pass:
1. Added repo-scan guard (`tests/test_prism_execution_bypass_audit.py`) to enforce single active create-order caller.
2. Enforced `decision_artifact_id` in `KalshiRestClient.create_order`.
3. Enforced posterior + artifact checks in `execute_from_decision`.

Result:
- in-scope launch authority is PRISM decision path only.
