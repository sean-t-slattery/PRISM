# DASHBOARD_OVERHAUL_MARKET_PLAYBACK_DATA_MODEL

## Entity: playback_point
- `market_id` (string)
- `timestamp` (ISO-8601)
- `price` (float 0..1)
- `point_type` (`signal`|`resolution`)

## Entity: leakage_window
- `market_id`
- `filter_name`
- `start_time`
- `end_time`
- `source`
- `is_explicit`

## Entity: trade_marker
- `trade_id`
- `market_id`
- `strategy_id`
- `timestamp`
- `action` (`BUY`|`SELL`)
- `contract_side` (`YES`|`NO`)
- `qty`
- `price`
- `position_effect` (`OPEN`|`CLOSE`)

## Joins
- playback_point ↔ trade_marker by (`market_id`, nearest `timestamp`)
- playback_point ↔ leakage_window by (`market_id`, timestamp interval overlap)
- trade_marker ↔ pnl_timeseries by (`strategy_id`, `market_id`, `timestamp`)
