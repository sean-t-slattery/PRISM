# DASHBOARD_OVERHAUL_DELEGATION_LEDGER

## Governance rule
The director is coordinating, validating, and integrating. Implementation ownership is distributed across specialized lanes. Percentages below reflect current implementation share for this overhaul slice, not long-run maintenance.

| Work package | Owner | Supporting teams | Required outputs | Status | Director role | Director % | Delegated % |
|---|---|---|---|---|---|---:|---:|
| Canonical PnL layer | PnL / Backtesting / Risk | Data Engineering, QA | `DASHBOARD_OVERHAUL_PNL_*`, canonical pnl datasets | IN_PROGRESS | validate formulas, review consistency | 35 | 65 |
| Full-depth orderbook ingestion | Orderbook / Market Data Engineering | Data Engineering, QA | orderbook schema, gap/index reports, canonical snapshots | IN_PROGRESS | verify coverage honesty | 25 | 75 |
| Market playback layer | Dashboard / Product UX / Visualization | Backend/API, Data Engineering | playback specs, range views, leakage placement | IN_PROGRESS | integration review | 30 | 70 |
| Trade markers and directional annotation | Dashboard / Product UX / Visualization | PnL/Risk, Backend/API | marker spec, dictionary, visual QA | IN_PROGRESS | semantic validation | 30 | 70 |
| Cumulative PnL linkage | PnL / Backtesting / Risk | Frontend, Backend/API, QA | linkage spec, validation, drilldown map | IN_PROGRESS | reconcile sums | 35 | 65 |
| Operable strategy listing and layman explanations | Governance / Documentation / Compliance | Product UX | strategy registry, layman summaries, UI spec | COMPLETE (INITIAL) | approve wording + status boundaries | 20 | 80 |
| Frontend / Vercel app | Dashboard / Product UX / Visualization | Backend/API | `deployment/vercel-frontend/*`, UI architecture docs | IN_PROGRESS | acceptance review | 25 | 75 |
| Backend / Render API | Backend / API / Data Engineering | QA | `deployment/render-backend/*`, API docs | IN_PROGRESS | route/data contract review | 25 | 75 |
| QA / Consistency sweep | QA / Reliability / Consistency Review | All lanes | QA plan/results, consistency matrix, boundary check | IN_PROGRESS | final sign-off | 20 | 80 |
| Repo/deploy audit and commit ledger | Governance / Documentation / Compliance | Release coordination | repo path audit, target map, commit log | IN_PROGRESS | milestone gating | 20 | 80 |

## Current governance verdict
- Delegation requirement: **satisfied structurally**
- Completion requirement: **not yet satisfied end-to-end**
- Risk: if remaining code integration is completed primarily by the director, delegation compliance degrades; current record preserves lane ownership but implementation completion is still being finalized.
