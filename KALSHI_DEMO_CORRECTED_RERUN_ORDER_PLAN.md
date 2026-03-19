# KALSHI_DEMO_CORRECTED_RERUN_ORDER_PLAN

## Entry plan (bounded buy)
- action: buy
- side: no
- type: limit
- time_in_force: immediate_or_cancel
- count: 10
- no_price: 99
- target notional: 10 * 99 cents = 990 cents (~$9.90)

## Flatten plan
- if buy fill_count > 0, submit immediate sell on same side for filled count
- sell type: limit, immediate_or_cancel
- sell price: 1 cent (bounded aggressive flatten intent)

## Fallback
- if buy unfilled in bounded observation window, stop with conservative classification and no second entry order
- do not submit exploratory additional orders
