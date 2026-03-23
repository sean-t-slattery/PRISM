# PRISM_SHADOW_MODE_VALIDATION

Shadow runs:
- `prism-overhaul-shadow-20260323T0015Z`
- `prism-overhaul-shadow-retest2-20260323T0024Z`

Observed:
- 3 decisions generated
- 2 TRADE, 1 NO_TRADE
- posterior decision artifacts emitted for all records
- shadow comparison table written

This proves the new path can abstain and that trade authority is not spread/depth-only.
