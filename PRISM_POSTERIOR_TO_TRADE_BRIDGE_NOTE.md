# PRISM_POSTERIOR_TO_TRADE_BRIDGE_NOTE

Bridge added in this pass:
- candidate market snapshot + recent trades
- -> `build_prism_decision(...)`
- -> posterior-driven decision artifact
- -> `execute_from_decision(...)`
- -> order lifecycle execution and flattening

Heuristics remain auxiliary only for candidate discovery in the new validation path.
Final trade authority is the PRISM decision artifact.
