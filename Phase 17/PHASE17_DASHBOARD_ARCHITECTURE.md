# Phase 17 Dashboard Architecture

Canonical implementation path:

- `Phase 17/PHASE17_DASHBOARD_IMPLEMENTATION_CODE/`

## Topology

- Frontend (Next.js + Tailwind + Recharts)
  - `frontend/app/page.tsx`
  - presents all required review panels
- Backend (FastAPI)
  - `backend/app/main.py`
  - reads canonical PRISM artifacts under `results/*/analysis/*.csv` and `results/<campaign>/<experiment>/summary.json`
  - provides typed panel endpoints for observability

## Data flow

1. FastAPI loads canonical campaign tables.
2. Backend computes panel-ready aggregates (cohorts, trigger states, failure modes, queue, orderbook proxies).
3. Next.js requests endpoint payloads and renders chart panels with context metadata (scope/source/freshness/question).

## Endpoint map

- `/api/overview`
- `/api/positions`
- `/api/pnl`
- `/api/cohorts`
- `/api/observability`

## Governance alignment

- local only
- paper only
- no live trades
- no ad hoc temporary files
- provenance + freshness emitted at endpoint level
