# PRISM_DECISION_INTERFACE_IMPLEMENTATION_NOTE

Implemented interface location:
- `src/prism_director/trading/prism_decision.py::build_prism_decision`

Implemented payload fields include:
- `market_id`
- `decision_artifact_id`
- `prior_components`
- `likelihood_inputs`
- `offsets_applied`
- `posterior.mean_yes`, `posterior.var`, `posterior.confidence`, `posterior.edge_yes`, `posterior.edge_no`
- `recommendation.side`, `recommendation.max_entry_price_cents`, `recommendation.recommended_count`
- `decision` and `no_trade_reason`

Fail-closed:
- invalid/missing market or posterior computation failure yields `NO_TRADE`.
