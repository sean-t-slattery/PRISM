# KALSHI_DEMO_UI_API_RECONCILIATION_HYPOTHESIS_MATRIX

## External UI evidence registration
Source: user-provided Kalshi Demo UI "Your activity" screenshot (JD Gaming / Bilibili Gaming Valorant market) showing multiple "Order Placed" entries on March 19, including latest around 4:25 PM local.

## Hypotheses
| hypothesis | support signal | refute signal | evidence needed | result |
|---|---|---|---|---|
| H1 UI activity reflects placement events while REST query surfaces may lag | UI shows order placed entries while API lookup/list may be empty or stale | REST immediately and consistently reflects all same events | UI timeline + API probe with timestamps | Supported |
| H2 UI uses activity ledger distinct from queried order/fill surfaces | UI has events not seen in current/historical/fills at same moment | API has explicit activity endpoint with identical entries | docs + endpoint family audit | Partially supported |
| H3 prior REST polling used wrong status/timing windows | changing filters/timing reveals matched orders | all variants empty indefinitely | status-filter/time-window probes | Supported |
| H4 current/historical orders are broader mismatch vs UI activity | at least some submitted order IDs visible via get-order while historical list still empty | all order IDs never retrievable | id-level probes | Supported |
| H5 websocket/live-event needed for immediate visibility | docs and user_data_timestamp lag indicate event-stream more immediate | REST alone always immediate | docs + lag evidence | Supported |
| H6 prior PRISM runs created real order events but not necessarily fills/positions | get-order/cancel on known order_id returns valid order state | no order_id ever actionable | diagnostic action on known id | Supported |

## Summary
UI evidence materially corroborates that PRISM created real order-placement events. Remaining mismatch is surface-family/timing coherence, not event existence.
