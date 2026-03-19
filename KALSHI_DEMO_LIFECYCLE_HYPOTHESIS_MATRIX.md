# KALSHI_DEMO_LIFECYCLE_HYPOTHESIS_MATRIX

## Baseline run under investigation
- source artifact: `runs/kalshi-demo-write-validate-20260319T2050Z/kalshi_demo_write_validation/write_validation.json`
- submission returned order_id: `152b0094-c4ec-4c73-984e-d155134694d5`

| hypothesis | support signal | refute signal | required evidence | result |
|---|---|---|---|---|
| H1 wrong single-order lookup endpoint path | docs indicate different path than implementation | docs match implementation path | openapi contract + code audit | **Refuted** (path `/portfolio/orders/{order_id}` was already used for lookup) |
| H2 wrong identifier field used | docs require `id` not `order_id` and implementation used wrong field | response `order_id` accepted in successful cancel call | response payload + diagnostic cancel action | **Refuted** (order_id usable) |
| H3 current vs historical surface mismatch | `GET /portfolio/orders` empty while `historical` has entry | both empty and user-data timestamp stale | read-surface polling + timestamp | **Partially supported** (query surfaces lagged; both remained empty in probe window) |
| H4 cancel endpoint contract mismatch | cancel call to `/cancel` returns 404; docs specify different path | cancel works at docs path | contract reconciliation + diagnostic call | **Supported and resolved** |
| H5 decrease endpoint is true cleanup path | decrease succeeds where cancel fails | cancel succeeds with docs path and decrease fails on canceled order | diagnostic action on same order | **Partially supported** (decrease is valid contract, but not required when delete-cancel succeeds) |
| H6 eventual consistency/timing lag | user-data timestamp significantly behind wall-clock; query service not reflecting recent order | immediate query surfaces reflect order | `/exchange/user_data_timestamp` polling + read probes | **Supported** |
| H7 websocket/live-event required for immediate lifecycle | docs recommend websocket for most accurate immediate state | REST query surfaces immediately consistent | docs + timestamp behavior | **Supported (operational guidance)** |
| H8 local PRISM state capture gap | script lacks key fields to audit post-submit | enriched capture includes ids/timestamps/snapshots | code audit + patch | **Supported and remediated** |
| H9 submission accepted but not persisted | submission returns order object but no follow-up visibility anywhere | docs-correct cancel returns stateful response for same order_id | diagnostic cancel success payload | **Refuted** |

## Conclusion
Primary ambiguity causes were:
1) incorrect cancel endpoint in implementation, and
2) lag/visibility limits in query surfaces (`query-exchange`) relative to write-time response surfaces.
