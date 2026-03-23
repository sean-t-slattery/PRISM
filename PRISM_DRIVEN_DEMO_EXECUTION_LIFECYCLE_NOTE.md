# PRISM_DRIVEN_DEMO_EXECUTION_LIFECYCLE_NOTE

Lifecycle artifact:
- `runs/prism-overhaul-real-demo-20260323T0144Z/prism_driven_demo_validation/posterior_decision_trace.jsonl`

Observed lifecycle:
- decision: TRADE
- buy submitted and filled
- flatten sell submitted and filled
- post state resolved flat

Causal tie:
- buy payload and sell payload include decision artifact linkage metadata
- execution launched only after decision artifact generation
