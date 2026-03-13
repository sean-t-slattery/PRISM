# DASHBOARD_OVERHAUL_QA_PLAN

## QA intent
Prove the overhaul is traceable and non-misleading across docs, ETL outputs, backend routes, and frontend assets.

## Test matrix
| QA ID | Check | Method | Pass criteria |
|---|---|---|---|
| QA-01 | Deliverable completeness | Verify all required overhaul artifacts exist | 37/37 required artifacts present |
| QA-02 | Canonical data materialization | Verify ETL emits required csv/json files under `dashboard_overhaul/data/` | Required files present and loadable |
| QA-03 | PnL arithmetic | Compare realized trade pnl sum to final cumulative pnl | Exact equality |
| QA-04 | Market coverage | Confirm every resolved tested market has playback, orderbook, and trade JSON | 7/7 resolved markets covered |
| QA-05 | Strategy coverage | Confirm operable strategy registry and summaries exist | Strategy ids load and match |
| QA-06 | Leakage visibility | Confirm leakage boundary artifacts exist and load | Non-empty artifact or explicit unavailable marker |
| QA-07 | Backend route integrity | Exercise backend endpoints via local test client | 200 responses for canonical happy paths |
| QA-08 | Frontend asset integrity | Check static asset set + JS syntax | All files exist; JS parses |
| QA-09 | Paper-only boundary | Confirm no live trading / no external calls added | PASS boundary check |
| QA-10 | Full-depth honesty | Confirm gap files disclose missing resolved-market full depth | Gap explicitly recorded |

## Execution order
1. ETL materialization
2. Data arithmetic and coverage checks
3. Backend endpoint smoke
4. Frontend asset smoke
5. Boundary and governance review
