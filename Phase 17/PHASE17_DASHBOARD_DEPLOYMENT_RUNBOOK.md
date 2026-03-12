# Phase 17 Dashboard Deployment Runbook (Local)

Canonical code path:
- `Phase 17/PHASE17_DASHBOARD_IMPLEMENTATION_CODE/`

## 1) Backend (FastAPI)

```bash
cd "Phase 17/PHASE17_DASHBOARD_IMPLEMENTATION_CODE/backend"
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Health check:

```bash
curl http://127.0.0.1:8000/api/overview
```

## 2) Frontend (Next.js)

```bash
cd "Phase 17/PHASE17_DASHBOARD_IMPLEMENTATION_CODE/frontend"
npm install
NEXT_PUBLIC_API_BASE=http://127.0.0.1:8000 npm run dev
```

Open:
- `http://127.0.0.1:3000`

## 3) Expected panel coverage

The UI includes all mandatory governance panels including provenance/freshness, cohort, failure-mode, research queue, and orderbook-enrichment sections.

## 4) Troubleshooting

- If frontend cannot reach API, confirm `NEXT_PUBLIC_API_BASE` and backend port.
- If API fails loading data, verify canonical artifacts exist:
  - `results/REALDATA_GRID_RUN/analysis/global_experiment_table.csv`
  - `results/REALDATA_EXPANDED_VALIDATION/analysis/global_experiment_table.csv`

## 5) Paper-only operating boundary

- No live trades.
- Dashboard reads repository artifacts only.
