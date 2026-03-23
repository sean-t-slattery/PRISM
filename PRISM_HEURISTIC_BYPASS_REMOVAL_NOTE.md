# PRISM_HEURISTIC_BYPASS_REMOVAL_NOTE

In-scope closeout:
- Active create-order caller constrained to `scripts/run_prism_driven_demo_validation.py`.
- Connector enforces `decision_artifact_id` presence on create-order.
- `tests/test_prism_execution_bypass_audit.py` guards callsite regression.

Heuristics remain auxiliary for candidate discovery only.
