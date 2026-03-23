# PRISM_OVERHAUL_INTEGRATION_SEAM_NOTE

Exact seam: candidate-to-order handoff.

Where heuristics previously dominated:
- `src/prism_director/market_discovery/workflow.py::run_kalshi_market_discovery`
- heuristic scoring before ranking/selection
- execution-oriented scripts cited by user (`run_unrestricted_demo_ladder.py` -> `run_demo_websocket_fill_cycle.py`)

Where PRISM now enters in the new path:
- `scripts/run_prism_driven_demo_validation.py`
- before any execution attempt, each candidate is passed to
  `src/prism_director/trading/prism_decision.py::build_prism_decision`
- execution consumes the decision artifact via
  `scripts/run_prism_driven_demo_validation.py::execute_from_decision`
