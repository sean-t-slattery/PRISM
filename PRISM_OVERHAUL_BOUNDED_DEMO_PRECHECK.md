# PRISM_OVERHAUL_BOUNDED_DEMO_PRECHECK

Precheck for bounded demo run via PRISM-driven path:
- env: demo (set in run command)
- write-enable gate: set
- approval token: set
- posterior artifact enforcement: enabled
- connector artifact gate: enabled
- auth: unavailable (hard blocker)

Precheck result:
- FAIL (auth blocker)
