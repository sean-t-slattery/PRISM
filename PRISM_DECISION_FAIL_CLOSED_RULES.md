# PRISM_DECISION_FAIL_CLOSED_RULES

Fail closed if any of the following are true:
- posterior unavailable
- missing `decision_artifact_id`
- missing recommendation side/price/size for TRADE
- uncertainty / edge thresholds fail
- auth unavailable
- demo write gate invalid
- execution path missing audit trace sink
