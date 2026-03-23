# PRISM_DECISION_INTERFACE_SPEC

Mandatory fields:
- `decision_artifact_id`
- `market_id`
- `prior_components`
- `likelihood_inputs`
- `offsets_applied`
- `posterior.mean_yes`
- `posterior.var`
- `posterior.confidence`
- `recommendation.side`
- `recommendation.max_entry_price_cents`
- `recommendation.recommended_count`
- `decision` (`TRADE` or `NO_TRADE`)
- `no_trade_reason`

Execution may not launch if artifact missing or incomplete.
