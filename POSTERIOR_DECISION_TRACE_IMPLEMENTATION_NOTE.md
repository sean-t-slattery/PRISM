# POSTERIOR_DECISION_TRACE_IMPLEMENTATION_NOTE

Trace implementation:
- `scripts/run_prism_driven_demo_validation.py` writes
  `posterior_decision_trace.jsonl` per run.

Trace records include:
- market candidate snapshot and decision artifact
- no-trade or trade recommendation
- execution outcome (if execution attempted)

Shadow comparison file:
- `SHADOW_DECISION_COMPARISON_TABLE.csv`
