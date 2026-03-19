# KALSHI_DEMO_WRITE_WORKFLOW_REVALIDATION_NOTE

## Workflow coherence checks
- Auth remains valid (`/portfolio/balance` pass)
- Read-only smoke rerun pass after write validation:
  - `runs/kalshi-demo-readonly-20260319T2051Z/kalshi_demo_read_only/read_only_smoke.json`
- Integrated workflow run artifacts remain present under:
  - `runs/20260319T195909Z/live_kalshi/`

## Coherence judgement
Connector-level write submission was gated and bounded, but lifecycle observation mismatch (submission success + lookup/cancel 404 + empty order snapshots) prevents strong write-path readiness claim.
