# KALSHI_DEMO_WEBSOCKET_FILL_RERUN_ORDER_PLAN

## Entry (fill-oriented, bounded)
- market: KXVALORANTGAME-26MAR20BLGJDG-JDG
- side: no
- type: limit
- tif: good_till_cancelled
- count: 10
- no_price: 99
- notional: 990 cents (~$9.90)

## Exit (immediate flatten if entry fills)
- action: sell
- type: limit
- tif: immediate_or_cancel
- count: actual filled quantity
- no_price: 1

## Fallback
- if entry unfilled in bounded window: cancel/decrease and stop conservatively (no second entry).
