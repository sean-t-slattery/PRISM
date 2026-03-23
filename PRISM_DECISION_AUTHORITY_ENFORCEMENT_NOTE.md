# PRISM_DECISION_AUTHORITY_ENFORCEMENT_NOTE

Enforcement added:
- `execute_from_decision` blocks if `posterior` missing.
- `execute_from_decision` blocks if `decision_artifact_id` missing.
- `KalshiRestClient.create_order` blocks if `decision_artifact_id` missing.

Limit of this pass:
- these rules fully govern the new validation path, but legacy heuristic launch scripts remain present.
