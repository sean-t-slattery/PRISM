# PHASE17_GOVERNANCE_SPEC.md

## Phase 17 — Live Dashboard and Observability Layer

### Objective
Build a locally hosted, visually strong, intuitive, review-grade PRISM dashboard for paper-desk monitoring.

### Stack (fixed)
- frontend: React / Next.js
- backend: FastAPI
- charts: Plotly and/or Recharts
- UI: Tailwind
- optional: Framer Motion, Lucide React
- local hosting: required
- simulated real-time PnL tracking: required

### Mandatory requirements
1. Build dashboard in canonical repo app location.
2. Keep dashboard code repo-native and documented.
3. UI must be appealing, intuitive, simple, review-grade.
4. Include panels for:
   - current paper positions
   - simulated real-time/near-real-time PnL
   - realized vs unrealized where applicable
   - historical-half vs forward-half performance
   - aligned vs non-aligned cohort performance
   - YES vs NO splits
   - contract-price bucket performance
   - market-family performance
   - small-cap feasibility metrics
   - trigger/monitor status
   - correction events
   - provenance/freshness status
5. Include cohort-based evaluation dashboards.
6. Include strategy failure-mode attribution panels.
7. Include research queue visibility:
   - FIX_HERE
   - TRY_ELSEWHERE
   - TRY_SOMETHING_NEW
8. Include orderbook-enrichment panels:
   - spread context
   - slippage estimates
   - liquidity filters
   - execution feasibility
9. Read from canonical metrics/state, not ad hoc temporary files.
10. Must run locally from repo with clear runbook.

### Required deliverables
- PHASE17_DASHBOARD_ARCHITECTURE.md
- PHASE17_DASHBOARD_STACK_DECISION.md
- PHASE17_DASHBOARD_UI_SPEC.md
- PHASE17_DASHBOARD_METRIC_REGISTRY.csv
- PHASE17_DASHBOARD_IMPLEMENTATION_CODE/ (canonical repo path)
- PHASE17_DASHBOARD_DEPLOYMENT_RUNBOOK.md
- PHASE17_LIVE_PNL_SIMULATION_SPEC.md
- PHASE17_COHORT_EVALUATION_DASHBOARD_SPEC.md
- PHASE17_ORDERBOOK_ENRICHMENT_PANEL_SPEC.md
- PHASE17_STRATEGY_FAILURE_MODE_PANEL_SPEC.md
- PHASE17_RESEARCH_QUEUE_PANEL_SPEC.md
- PHASE17_DELEGATION_LEDGER.md

### Visual quality hard rule
No blank panels, unlabeled charts, placeholder blocks, or missing context numbers.
Each panel/chart must state:
- title
- scope
- source
- freshness
- decision question answered

### Minimum success criteria
- dashboard runs locally from canonical repo code
- dashboard is appealing and easy to use
- meaningful metrics + simulated real-time PnL visible
- review-grade utility (not decorative)
- metric registry documents all displayed fields

### Hard constraints
- paper-only; no live trades
- director must delegate substantive implementation across dashboard/backend/API/UX teams
