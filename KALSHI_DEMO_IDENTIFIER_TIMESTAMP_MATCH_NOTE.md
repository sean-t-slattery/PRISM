# KALSHI_DEMO_IDENTIFIER_TIMESTAMP_MATCH_NOTE

## Matching method
- matched PRISM run artifact timestamps/order IDs against UI activity times (local CDT, rounded minute granularity).
- used market/ticker consistency as secondary confidence signal.

## Result
- UI evidence materially corroborates that prior PRISM submissions created real order-placement activity.
- Exact second-level matching is not possible from screenshot-level rounded timestamps.
- Confidence remains high for the ~4:25 PM entry corresponding to the 21:26Z corrected rerun submission.

## Remaining uncertainty
- UI captures "Order Placed" events, which do not guarantee fill/open-state persistence.
