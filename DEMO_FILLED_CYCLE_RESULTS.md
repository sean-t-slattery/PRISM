# DEMO_FILLED_CYCLE_RESULTS

## Stage B result
Stage B blocker cleared with one bounded real demo fill-and-flatten cycle.

## Primary artifact
- `runs/kalshi-demo-stageb-fillproof-20260319T2300Z/kalshi_demo_ws_fill_cycle/cycle.json`

## Entry evidence
- order_id: `4d65d03d-0b44-436f-8393-e1e0672ca164`
- side: `yes`
- ticker: `KXNBASPREAD-26MAR19MILUTA-UTA20`
- count requested: `142`
- buy fill observed: `142`
- buy status: `executed`
- taker fill cost dollars: `9.940000`

## Exit evidence
- sell order_id: `8d808fb5-2446-4d21-9ded-f9bdb0f6adf9`
- sell fill observed: `142`
- sell status: `executed`
- sell taker fill cost dollars: `133.480000`

## Lifecycle surfaces used
- write acknowledgment
- `GET /portfolio/orders/{order_id}`
- `GET /portfolio/fills`
- `GET /portfolio/positions`
- `GET /exchange/user_data_timestamp`
- local cycle artifact capture

## Websocket note
- connected: `False`
- note: `websocket user-event capture unavailable in this harness; fallback to REST+local capture`
- error: `Handshake status 401 Unauthorized -+-+- {'content-type': 'application/json; charset=utf-8', 'content-length': '80', 'connection': 'close', 'date': 'Thu, 19 Mar 2026 23:07:21 GMT', 'content-security-policy': "default-src 'none';", 'strict-transport-security': 'max-age=31536000; includeSubDomains', 'x-content-type-options': 'nosniff', 'x-cache': 'Error from cloudfront', 'via': '1.1 6c631b4a31fdb4facbfa609dbecec584.cloudfront.net (CloudFront)', 'x-amz-cf-pop': 'ORD58-P10', 'x-amz-cf-id': 'M1nNwRaTis5gAhSu5ARZrkZuNLX1U1QJUsZq18g6PWaxsWXIGtOSEw=='} -+-+- b'{"code":"token_authentication_failure","message":"token authentication failure"}'`

## Adjudication
- filled entry: `True`
- immediate flatten: `True`
- final flat state: `True`
