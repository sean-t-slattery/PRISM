# PRISM_POSTERIOR_GATE_AUDIT

Gate posture in PRISM-driven runner:
- `KALSHI_ENV=demo`
- `KALSHI_DEMO_WRITE_ENABLE=1`
- approval token match

Posterior gate posture:
- execution path blocks without `posterior` object
- execution path blocks without `decision_artifact_id`
- connector blocks create-order without `decision_artifact_id`
