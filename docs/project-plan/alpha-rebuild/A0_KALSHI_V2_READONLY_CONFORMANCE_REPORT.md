# A0.2 — Kalshi V2 read-only fixture conformance

**Assessment date:** 2026-09-05
**Scope:** offline documented-shape fixture validation and connector read-path
checks only.  No credentialed REST request, WebSocket connection, demo order,
production order, or other mutation was made.
**Result:** **FIXTURE CONTRACT PASS / RUNTIME INTEGRATION NO-GO**.

## Evidence produced

- Fixture corpus:
  `src/prism_kalshi_live/fixtures/kalshi_v2_readonly/`
- Offline validator:
  `scripts/alpha_rebuild/validate_kalshi_v2_readonly_contract.py`
- Machine-readable result:
  `A0_KALSHI_V2_READONLY_CONFORMANCE.json`
- Focused regression coverage:
  `tests/test_kalshi_v2_readonly_conformance.py`

The corpus contains 10 synthetic/redacted, documented-shape fixtures for
markets, orderbook, public trades, orders, a single order, fills, positions,
and three WebSocket messages.  Each fixture records an official documentation
source URL, a review date, a synthetic/non-venue-capture provenance marker, an
arrival timestamp, a GET request path, and a SHA-256 of the preserved response
payload.

The validator checks the currently documented V2 minimum shapes:

- cursor pagination for markets, trades, orders, fills, and positions;
- fixed-point orderbook price/count levels;
- canonical `outcome_side` and `book_side` on orders, fills, and public trades;
- `order_id` as the fixture-only order/fill reconciliation key;
- fixed-point `fee_cost` on fills; and
- `ts_ms` preference for public-trade and orderbook-delta WebSocket messages.

Unknown response fields are preserved rather than stripped.  The client read
path now sends the documented `ticker` and `min_ts` query names for trades, and
its private transport helper refuses every non-GET request or request body
before it constructs a URL or opens a network connection.

## Command and result

```bash
python3 scripts/alpha_rebuild/validate_kalshi_v2_readonly_contract.py \
  --check \
  --out docs/project-plan/alpha-rebuild/A0_KALSHI_V2_READONLY_CONFORMANCE.json
```

Result: **PASS** — 10 fixtures, 10 endpoint/message kinds, zero validation
failures, and every fixture fill joins a fixture order by `order_id`.

## Official contract sources

- [Get Markets](https://docs.kalshi.com/api-reference/market/get-markets)
- [Get Market Orderbook](https://docs.kalshi.com/api-reference/market/get-market-orderbook)
- [Get Trades](https://docs.kalshi.com/api-reference/market/get-trades)
- [Get Orders](https://docs.kalshi.com/api-reference/orders/get-orders)
- [Get Order](https://docs.kalshi.com/api-reference/orders/get-order)
- [Get Fills](https://docs.kalshi.com/api-reference/portfolio/get-fills)
- [Get Positions](https://docs.kalshi.com/api-reference/portfolio/get-positions)
- [Public Trades WebSocket](https://docs.kalshi.com/websockets/public-trades)
- [Orderbook Updates WebSocket](https://docs.kalshi.com/websockets/orderbook-updates)
- [Authenticated Requests](https://docs.kalshi.com/getting_started/quick_start_authenticated_requests)

## What this closes—and what it does not

This completes the **offline fixture-and-contract** portion of A0.2.  It does
not establish that either Kalshi host accepts credentials, that an API clock is
within tolerance, that a response stream is complete, that live pagination,
historical cutoffs, fee treatment, private WebSocket channels, idempotency, or
reconciliation work in an account, or that the program may place orders.

The remaining A0.2 runtime integration proof needs separately scoped,
read-only credentials and an explicit data-lineage plan.  All connector
mutation methods and retired launchers remain fail-closed regardless of that
future proof.
