# PRISM_OVERHAUL_PREEXEC_AUTHORITY_RECHECK

Authority recheck before execution:
- posterior decision artifact generated prior to execution
- decision contains side/price/size/no-trade fields
- execution path requires `posterior` + `decision_artifact_id`
- connector `create_order` enforces artifact presence
- bypass audit test remains passing
