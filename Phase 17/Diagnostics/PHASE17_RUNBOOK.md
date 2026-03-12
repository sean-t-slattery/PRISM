# Phase 17 Runbook — PRISM Dashboard Product / Observability Build

## Objective
Run a repo-native dashboard suitable for real PRISM paper-desk review.

## Start dashboard locally
From repo root:

```bash
python3 dashboard/run_dashboard.py
```

Then open:

- `http://127.0.0.1:8050/`

Optional host / port override:

```bash
python3 dashboard/run_dashboard.py --host 127.0.0.1 --port 8067
```

## Available routes

- `/` — main dashboard UI
- `/api/state` — campaign metadata, filters, KPI summaries, metric dictionary reference
- `/api/experiment?campaign=<CAMPAIGN>&id=<EXPERIMENT_ID>` — per-experiment detail
- `/api/metric_dictionary` — documented metrics used in the UI
- `/api/health` — basic runtime / hash-integrity health summary

## What the dashboard shows

- campaign-level KPI cards
- filterable experiment selection
- posterior trajectory with normal-approx 90% band
- evidence-strength vs posterior mean plot
- 3D-ish review surface (`time × strength × p̂`)
- selected experiment tables (global metrics + posterior + evidence stats)
- metric dictionary panel
- embedded static repo figures for broader paper-review context

## Data sources

Read-only artifact inputs:

- `results/REALDATA_GRID_RUN/analysis/*.csv`
- `results/REALDATA_EXPANDED_VALIDATION/analysis/*.csv`
- `results/<campaign>/<experiment_id>/summary.json`
- `results/<campaign>/<experiment_id>/artifact_hashes.json`

## Validation artifact generation

```bash
python3 scripts/generate_phase17_dashboard_artifacts.py
```

Outputs:

- `Phase 17/PHASE17_DASHBOARD_VALIDATION.json`
- `Phase 17/PHASE17_DASHBOARD_VALIDATION.png`

## Constraints / posture

- local-only artifact reader
- no Databento calls
- no writes under `results/`
- paper-facing, but still subject to repo README claim discipline
