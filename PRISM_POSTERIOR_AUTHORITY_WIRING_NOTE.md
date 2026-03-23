# PRISM_POSTERIOR_AUTHORITY_WIRING_NOTE

Posterior authority wiring:
- Candidate market + trades -> `build_prism_decision(...)`
- Decision artifact -> `execute_from_decision(...)`
- Execution launches only when `decision == TRADE` and artifact checks pass.

Trade controls now sourced from posterior artifact:
- trade/no-trade
- side
- max entry price
- recommended size
