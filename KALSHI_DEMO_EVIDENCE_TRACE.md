# KALSHI_DEMO_EVIDENCE_TRACE

## External UI corroboration
- User-provided Kalshi Demo UI activity evidence (JDG/BLG market) showing multiple "Order Placed" entries on March 19, including latest around 4:25 PM local.
- Registered in: `KALSHI_DEMO_UI_API_RECONCILIATION_HYPOTHESIS_MATRIX.md`

## Contract and endpoint-family reconciliation
- `KALSHI_DEMO_UI_API_SURFACE_RECONCILIATION.md`
- `KALSHI_DEMO_UI_API_ENDPOINT_COMPARISON_TABLE.csv`
- official contract source: `https://docs.kalshi.com/openapi.yaml`

## Order/timestamp matching
- `KALSHI_DEMO_UI_API_ORDER_MATCH_TABLE.csv`
- `KALSHI_DEMO_IDENTIFIER_TIMESTAMP_MATCH_NOTE.md`

## API/UI lifecycle probe
- artifact: `runs/kalshi-demo-ui-api-reconcile-20260319T2218Z/kalshi_demo_ui_api_reconcile/reconcile_probe.json`
- summary: `KALSHI_DEMO_UI_API_LIFECYCLE_PROBE_RESULTS.md`

## Minimal diagnostic action on existing order id (no new order)
- artifact: `runs/kalshi-demo-ui-api-diagnostic-20260319T2220Z/kalshi_demo_ui_api_diagnostic/diagnostic.json`
- summary: `KALSHI_DEMO_UI_API_DIAGNOSTIC_ACTION_RESULTS.md`

## Websocket/event relevance
- `KALSHI_DEMO_WEBSOCKET_RELEVANCE_NOTE.md`

## Safety controls retained
- auth and boundary remain intact from prior pass artifacts
- default-off gate confirmation: `runs/kalshi-demo-writegate-20260319T2222Z/kalshi_demo_write_gate/write_gate_result.json`
