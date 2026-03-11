# LINKED_ONLY_SIMULATION_RECOMPUTE_REPORT

## Recompute Basis
- Raw simulator universe: 200 strategy IDs
- Linked-only valid universe for any gate-facing metric: 150 strategy IDs (`sim ∩ opt`)
- Excluded orphan universe: 50 IDs

## Raw vs Linked-only Metrics
| metric | raw (all sim IDs) | linked-only valid |
|---|---:|---:|
| sim_rows | 200 | 150 |
| unique_ids | 200 | 150 |
| positive_rate_pct | 100.0 | 100.0 |
| median_roi | 0.0248 | 0.0277 |
| p10_roi | 0.0148 | 0.0185 |
| mean_roi | 0.055962 | 0.069416 |
| total_net_pnl | 55970.0 | 52070.24 |

## Interpretation
Linked-only recompute removes orphan contribution from all gate-facing simulation summaries per hard rule.
Continuity remains insufficient for trade-placement approval because full tested-set chain completion is not achieved.
