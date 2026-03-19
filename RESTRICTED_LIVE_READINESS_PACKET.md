# RESTRICTED_LIVE_READINESS_PACKET

Pre-pilot checks:
- production read-only auth: PASS (`runs/kalshi-prod-readonly-20260319T2340Z/kalshi_prod_read_only/prod_read_only_verification.json`)
- production shadow-mode dry actions: PASS (`runs/kalshi-prod-shadow-20260319T2348Z/kalshi_prod_shadow_mode/shadow_mode.json`)
- explicit restricted envelope + kill-switch in place

Readiness decision:
- restricted live pilot approved for micro-size bounded cycles only.
