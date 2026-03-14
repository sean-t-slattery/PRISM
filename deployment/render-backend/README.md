# PRISM Dashboard Overhaul Backend (Render)

FastAPI backend for Workstream 8. This service is **paper-only** and serves ETL-produced JSON artifacts from:

- `dashboard_overhaul/data/`

No external API calls are used.

CORS is enabled for local dev and Vercel-hosted frontends via:
- `ALLOWED_ORIGINS` (optional comma-separated explicit allowlist)
- `ALLOWED_ORIGIN_REGEX` (default: `https://.*\\.vercel\\.app`)

## Structure

```text
deployment/render-backend/
  app/main.py
  app/schemas.py
  app/data_access.py
  requirements.txt
  render.yaml
```

## Local run

From repo root:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r deployment/render-backend/requirements.txt
uvicorn app.main:app --app-dir deployment/render-backend --reload
```

Or from `deployment/render-backend`:

```bash
uvicorn app.main:app --reload
```

## Canonical ETL files expected

Required base files:
- `strategy_registry.json`
- `strategy_summaries.json`
- `markets.json`
- `pnl_cumulative.json`
- `pnl_strategy.json`
- `leakage_boundaries.json`

Market/time-range specific files:
- `market_{market_id}_playback_{range}.json`
- `market_{market_id}_orderbook_{range}.json`
- `market_{market_id}_trades.json`

Where `range ∈ {day, week, full}`.

If any file is missing, the API returns a structured error envelope:

```json
{
  "ok": false,
  "error": {
    "code": "MISSING_CANONICAL_DATA",
    "message": "Required dashboard_overhaul ETL output is missing.",
    "details": {
      "required_file": "...",
      "data_root": "..."
    }
  }
}
```

## Endpoints

- `GET /health`
- `GET /api/strategy-registry`
- `GET /api/strategy-summaries`
- `GET /api/markets`
- `GET /api/market/{market_id}/playback?range=day|week|full`
- `GET /api/market/{market_id}/orderbook?range=day|week|full`
- `GET /api/market/{market_id}/trades`
- `GET /api/pnl/cumulative?strategy_id=&market_id=&range=`
- `GET /api/pnl/strategy/{strategy_id}`
- `GET /api/pnl/strategy-matrix`
- `GET /api/leakage-boundaries?market_id=`
