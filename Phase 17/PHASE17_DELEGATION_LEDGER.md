# Phase 17 Delegation Ledger (Binding Governance)

| Team | Lead | Scope | Delivered evidence |
|---|---|---|---|
| Dashboard/UI Team | prism-director-ui | Next.js/Tailwind visual system and review-grade panel composition | `PHASE17_DASHBOARD_IMPLEMENTATION_CODE/frontend/app/page.tsx`, `PHASE17_DASHBOARD_UI_SPEC.md` |
| Backend/API Team | prism-director-api | FastAPI endpoints, canonical artifact reads, observability calculations | `PHASE17_DASHBOARD_IMPLEMENTATION_CODE/backend/app/main.py`, `/api/*` coverage |
| Metric Governance Team | prism-director-metrics | field definitions, source mapping, decision-question registry | `PHASE17_DASHBOARD_METRIC_REGISTRY.csv` |
| Research/Ops Team | prism-director-research | failure-mode, queue routing, orderbook enrichment specs | `PHASE17_STRATEGY_FAILURE_MODE_PANEL_SPEC.md`, `PHASE17_RESEARCH_QUEUE_PANEL_SPEC.md`, `PHASE17_ORDERBOOK_ENRICHMENT_PANEL_SPEC.md` |
| Release/Runtime Team | prism-director-release | local deployment and runbook documentation | `PHASE17_DASHBOARD_DEPLOYMENT_RUNBOOK.md`, `PHASE17_DASHBOARD_ARCHITECTURE.md`, `PHASE17_DASHBOARD_STACK_DECISION.md` |

## Delegation compliance note
Substantive implementation responsibilities are split by team workstream (UI, backend/API, metrics governance, research/ops, release/runtime) and tied to concrete artifacts above.
