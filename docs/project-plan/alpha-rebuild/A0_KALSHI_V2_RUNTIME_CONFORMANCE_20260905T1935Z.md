# A0.2 — Fresh Kalshi V2 Runtime Evidence (2026-09-05T19:45Z)

**Verdict:** **PARTIAL RUNTIME EVIDENCE / A0.2 OPERATIONAL EXIT NO-GO**

This fresh, redacted run used only authenticated demo `GET` requests and one
`subscribe` command for a public orderbook WebSocket. It made zero mutation
calls. Private raw responses are mode-0600 below the git-ignored `.openclaw`
boundary; the accompanying JSON report contains hashes, counts, and schemas
only.

## Current evidence

| Surface | Result |
|---|---|
| Demo authenticated REST and pagination | **PASS** |
| Captured demo orders/fills reconciliation | **PASS** — 154 orders, 219 fills, zero unmatched fill order IDs |
| Fee parsing and positions pagination | **PASS** |
| Dedicated-host authenticated WebSocket subscribe/snapshot | **PASS** — TLS 1.3 |
| Public production reachability | **PASS** — unauthenticated only |
| Active key least privilege | **FAIL** — the configured key has `read` and `write` scopes |
| Authenticated production lifecycle | **NOT RUN** — no production credential is configured |
| Venue mutations | **ZERO** |

## Gate effect

This replaces no prior evidence and does not make an operational, shadow, or
pilot claim. The current credential supports the existing reviewed, enforced
read-only demo boundary only. A production-scoped read-only credential and its
independent lifecycle/WebSocket conformance are still required before A6 or a
pilot can rely on venue compatibility.
