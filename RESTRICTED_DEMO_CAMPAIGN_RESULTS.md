# RESTRICTED_DEMO_CAMPAIGN_RESULTS

## Canonical evidence set
- `runs/kalshi-demo-restricted-campaign-20260319T2325Z/restricted_demo_campaign/campaign_summary.json`
- `runs/kalshi-demo-restricted-extra-20260320T0020Z/kalshi_demo_ws_fill_cycle/cycle.json`
- `runs/kalshi-demo-ops-resume-20260320T0028Z/restricted_demo_campaign/campaign_summary.json`

## Outcome
Repeatability is now proven across multiple bounded demo cycles:
- campaign cycle 1: PASS (filled + flattened)
- campaign cycle 2: PASS (filled + flattened)
- extra bounded cycle: PASS (filled + flattened)
- resume bounded cycle: PASS (filled + flattened)

Observed failure mode:
- some subsequent attempts halted on `no_fillable_candidate`
- this is treated as an acceptable conservative stop condition for restricted demo autonomy, not as a gate bypass or exposure failure

## Stage C adjudication
Stage C is CLOSED for restricted-demo proof:
- repeated submission correctness proven
- repeated fill/position observability proven
- repeated flatten-to-flat proven
- gate integrity preserved
- no-candidate conditions fail closed
