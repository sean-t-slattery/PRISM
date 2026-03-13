# DASHBOARD_OVERHAUL_QA_RESULTS

Run timestamp: 2026-03-13 (America/Chicago)
Mode: repo-local ETL + backend/frontend smoke validation

## Result Summary
| QA ID | Status | Evidence |
|---|---|---|
| QA-01 Deliverable completeness | PASS | All 37 required overhaul artifacts now exist in `dashboard_overhaul/` |
| QA-02 Canonical data materialization | PASS | ETL wrote canonical csv/json payloads to `dashboard_overhaul/data/` |
| QA-03 PnL arithmetic | PASS | realized trade pnl sum = final cumulative pnl = 2.5 |
| QA-04 Market coverage | PASS | 7/7 resolved Stage3C markets have playback/orderbook/trades JSON |
| QA-05 Strategy coverage | PASS_WITH_LIMITATION | Operable strategy registry and summaries exist; current pnl slice materializes 1 operable strategy |
| QA-06 Leakage visibility | PASS | leakage windows and boundary JSON present and loaded |
| QA-07 Backend route integrity | PASS | FastAPI TestClient returned 200 for health, registries, markets, pnl, leakage, playback, orderbook, trades |
| QA-08 Frontend asset integrity | PASS | `index.html`, `app.js`, `styles.css`, `vercel.json` present; `node --check app.js` passes |
| QA-09 Paper-only boundary | PASS | file-backed ETL/backend/frontend only |
| QA-10 Full-depth honesty | PASS_WITH_GAP | Resolved Stage3C markets explicitly disclosed as best-quote-only, not falsely labeled full-depth |

## Open items
1. Resolved-market full-depth mismatch remains the largest blocker to calling the overhaul complete.
2. Frontend has static/canvas rendering but not a richer orderbook depth visualization yet.
3. Final hosted deployment verification is still pending.

## Overall verdict
**AMBER — reviewable and auditable locally, but not complete against the full resolved-market full-depth requirement.**
