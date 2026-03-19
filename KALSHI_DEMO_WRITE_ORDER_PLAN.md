# KALSHI_DEMO_WRITE_ORDER_PLAN

## Minimal bounded plan
- environment: demo only
- ticker: `KXVALORANTGAME-26MAR20BLGJDG-JDG`
- order type: `limit`
- action: `buy`
- side: `no`
- count: `1`
- no_price: `50`
- yes_price: null

## Gate conditions required
- `KALSHI_ENV=demo`
- `KALSHI_DEMO_WRITE_ENABLE=1`
- explicit `--execute`
- valid approval token match

## Cleanup plan
- attempt cancel through gated path using returned order id
- if cancel endpoint unavailable or order absent in follow-up query, document as lifecycle ambiguity and preserve conservative classification
