# KALSHI_DEMO_UI_API_LIFECYCLE_PROBE_RESULTS

## Probe run
- artifact: `runs/kalshi-demo-ui-api-reconcile-20260319T2218Z/kalshi_demo_ui_api_reconcile/reconcile_probe.json`
- poll count: 4

## Orders probed
- `94aabccf-7051-4ad0-9dff-a87477b0b0ef`
- `152b0094-c4ec-4c73-984e-d155134694d5`
- `f6bb7154-6f25-46cc-8364-65d2f7f74f9e`

## Surface findings
- `GET /portfolio/orders/{order_id}`:
  - first two IDs resolved successfully (resting / canceled statuses observed)
  - corrected-rerun ID remained not_found in this probe window
- `GET /portfolio/orders` (status-filtered): mostly empty
- `GET /historical/orders`: empty in probe window
- `GET /portfolio/fills`: empty for all probed IDs
- `GET /portfolio/positions`: empty for ticker
- `GET /exchange/user_data_timestamp`: lagged behind wall-clock and advanced slowly

## Interpretation
- API surfaces are not uniformly coherent at short horizons.
- UI "Order Placed" + write acknowledgments + actionable cancel on known id together confirm real order events occurred.
- Query/list/historical/fill surfaces appear lagged or incomplete for near-term forensic reconstruction.
