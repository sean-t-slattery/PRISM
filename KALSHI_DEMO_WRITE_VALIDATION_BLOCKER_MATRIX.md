# KALSHI_DEMO_WRITE_VALIDATION_BLOCKER_MATRIX

| blocker_id | exact_failure_condition | acceptable_evidence | unacceptable_substitute | pass_rule | fail_rule | dependent_artifacts |
|---|---|---|---|---|---|---|
| PREFLIGHT_REGRESSION | demo auth fails, tracked private key returns, or env targeting ambiguous | auth probe pass + tracked secret scan clear + demo env guards confirmed | relying on prior pass results only | all preflight checks pass in this run window | any preflight check fails | final decision, evidence trace, runbook |
| GATE_BYPASS | write can occur without full gate conditions | negative tests show each missing control blocks + no alternative ungated write script | one happy-path gate run only | all negative-path scenarios blocked and only one gated write entrypoint present | any missing condition still allows execution | gate spec/audit docs, decision |
| WRITE_LIFECYCLE_INCOHERENCE | submission accepted but lifecycle observation/cleanup not coherent | submission + order-state observation + cleanup/cancel behavior captured and explainable | submission response alone | lifecycle evidence coherent enough for narrow claim | lifecycle remains ambiguous/404-only with unresolved state | write execution/lifecycle docs, final decision |
