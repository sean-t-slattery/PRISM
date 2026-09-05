# A0.2 — Kalshi V2 compatibility and lifecycle report

**Assessment date:** 2026-09-05
**Method:** source-to-documentation mapping, frozen fixtures, and a bounded
credentialed runtime probe. No demo/production order or account mutation was
made.
**Verdict:** **OFFLINE + DEMO RUNTIME PARTIAL PASS / A0.2 NO-GO / NOT COMPATIBLE FOR A PILOT**.

The runtime delta is recorded in
[`A0_KALSHI_V2_RUNTIME_CONFORMANCE_REPORT.md`](A0_KALSHI_V2_RUNTIME_CONFORMANCE_REPORT.md).
It supersedes the initial statement that no credentialed request or WebSocket
connection had been made; it does not supersede any NO-GO boundary below.

The status board requires this report before any later shadow or pilot claim.
It does not authorize migration, authentication, demo activity, or order
placement.

## Official references used

- [API environments and endpoints](https://docs.kalshi.com/getting_started/api_environments)
- [Authenticated requests](https://docs.kalshi.com/getting_started/quick_start_authenticated_requests)
- [Create Order (V2)](https://docs.kalshi.com/api-reference/orders/create-order-v2)
- [Get Orders](https://docs.kalshi.com/api-reference/orders/get-orders)
- [Get Order](https://docs.kalshi.com/api-reference/orders/get-order)
- [Get Fills](https://docs.kalshi.com/api-reference/portfolio/get-fills)
- [WebSocket API](https://docs.kalshi.com/websockets)
- [API changelog](https://docs.kalshi.com/changelog)

The official documentation is the authority if this report and the repository
disagree. Review the changelog again immediately before any implementation
work: the API surface is actively changing.

## Source-to-contract matrix

| Lifecycle area | Current repository surface | Official current contract / observation | State and required resolution |
|---|---|---|---|
| Base URLs | `kalshi_rest._base_url()` uses the configured V2 host; authenticated clients now allowlist official hosts and the canonical V2 base path | Kalshi recommends `external-api.kalshi.com` and `external-api.demo.kalshi.co`; shared hosts remain supported | **DEMO SHARED + RECOMMENDED AUTH PASS / PRODUCTION PUBLIC REACHABILITY PASS / PRODUCTION AUTH UNVERIFIED**. Public cross-environment probes explicitly disable auth |
| REST signing | `KALSHI-ACCESS-KEY`, timestamp in ms, RSA-PSS SHA-256 over `timestamp + method + path` | This is the documented signing construction; the path excludes query parameters | **DEMO INTEGRATION PASS / LEAST-PRIVILEGE FAIL**. Query-free signing authenticated on both demo hosts, but the active key has `read` and `write` scopes; bearer and key-secret fallbacks remain outside the accepted contract |
| Legacy order create | Historical `POST /portfolio/orders` with `action`, `yes/no` side, cent prices | V2 event-market create uses `POST /portfolio/events/orders`, `bid/ask` book side, and fixed-point dollar price fields; legacy create is documented as deprecated | **RETIRED**. Connector rejects before HTTP. A future migration needs isolated fixtures, request-schema validation, idempotency tests, and fresh API review |
| Cancel / decrease | Historical `/portfolio/orders/{id}` and `/decrease` paths | Current V2 documentation/changelog refers to `/portfolio/events/orders/{order_id}` mutation paths | **RETIRED**. No lifecycle claim is permitted; validate cancellations, amendments, reduce-only behavior, and errors only after authorization |
| Order IDs / status | Fixture validator enforces `order_id`, canonical direction fields, lifecycle status, cursor, and full-payload preservation | Current order docs publish an order id and lifecycle fields but historical cutoff and payload evolution must be handled | **DEMO ACCOUNT CAPTURE PASS / PRODUCTION UNVERIFIED**. The bounded account capture observed 154 executed orders and exhausted the current cursor; historical-cutoff behavior remains a production-era concern |
| Fills / fees | Fixture validator requires `order_id`, `fee_cost`, book/outcome side, and fixed-point fields | Current fills document those fields; changelog notes `client_order_id` removal from fills | **DEMO ACCOUNT RECONCILIATION PASS / PRODUCTION UNVERIFIED**. All 219 fills joined to captured orders by `order_id`, order fill totals matched, and every fee field parsed; this does not establish a future fee model |
| Positions / balance | Positions fixture validates cursor and market/event position minimum fields; connector remains a raw read client | Portfolio endpoints are authenticated and live-account-shaped | **DEMO SNAPSHOT/PAGINATION PASS, ECONOMIC RECONCILIATION LIMITED**. The capture had no open positions; therefore exposure/cash/settlement arithmetic was not exercised |
| Websocket / feed time | A standard-library probe performs an authenticated handshake and permits only a public `orderbook_delta` subscription; polling retains canonical field preference | Current websocket docs require the authenticated `/trade-api/ws/v2` handshake and send a snapshot before deltas | **DEMO HANDSHAKE + SUBSCRIPTION + SNAPSHOT PASS / CONTINUOUS FEED UNVERIFIED**. TLS 1.3 and the documented subscription acknowledgement passed; no long-duration sequence/gap or private user-channel claim exists |
| Idempotency / duplicate protection | [`A0_IDEMPOTENCY_AND_RETRY_CONTRACT.json`](A0_IDEMPOTENCY_AND_RETRY_CONTRACT.json) freezes eight pure recovery scenarios and its [validation artifact](A0_IDEMPOTENCY_AND_RETRY_VALIDATION.json) passes; every ambiguous path is read/reconcile/halt-only and every connector mutation remains retired | Current V2 create requires `client_order_id`; official guidance identifies it as the deduplication key and documents duplicate conflict handling | **OFFLINE FAIL-CLOSED CONTRACT PASS / INDEPENDENT + LIVE MUTATION REVIEW UNVERIFIED**. The local validator passes, but no venue mutation behavior was exercised or authorized |
| Fee and tick rules | No current fee schedule or `price_level_structure` validation is bound to decisions | The changelog flags tick-size field deprecation and directs clients to current price-level structures | **UNVERIFIED / BLOCKING**. Version fee/tick data and invalidate affected evidence when it changes |

## Required read-only conformance plan

1. **COMPLETE (offline):** freeze a dated official API contract mapping and a redacted fixture corpus for markets, order book, trades, orders, fills, positions, and websocket messages.
2. **COMPLETE (offline):** validate documented minimum response shapes while preserving unknown fields and recording fixture schema version, source timestamp where supplied, arrival timestamp, cursor, and raw payload hash.
3. **PARTIAL (demo passed):** demo shared/recommended REST auth and dedicated WSS auth pass with GET/subscription-only tooling. Replace the active read+write key with a read-only key and capture authenticated production parity before completion.
4. **PARTIAL (runtime advanced):** query-free signing, account cursors, `order_id` joins, fee fields, host parity, TLS, WebSocket subscription, and a credential-free public 404 now have runtime evidence. Historical cutoffs, authenticated/throttling/server error cases, long-duration feed gaps, and clock-tolerance bounds remain open.
5. **PARTIAL (demo account passed):** the captured demo account reconciles all observed fills to orders and has no fill-count/fee parse mismatches. Open-position, cash, settlement, historical endpoint, and production reconciliation remain unexercised.
6. **COMPLETE (offline contract):** freeze acknowledged, rejected, unsent, duplicate-conflict, and ambiguous-response recovery rules that never permit automatic mutation. Independent review and later authorized venue validation remain required.
7. Keep all mutation methods retired until A0–A6 are green and the user supplies a scoped pilot authorization.

## What this report does not prove

It does not prove a least-privilege or production credential, historical-cutoff
behavior, long-duration feed health, open-position/cash/settlement
reconciliation, mutation idempotency, order submission/cancellation, a current
fee model, shadow parity, or PRISM alpha. It blocks—not accelerates—those claims
until the evidence chain is complete. See
`A0_KALSHI_V2_READONLY_CONFORMANCE_REPORT.md` for the narrower offline fixture
result and `A0_KALSHI_V2_RUNTIME_CONFORMANCE_REPORT.md` for the bounded runtime
result.
