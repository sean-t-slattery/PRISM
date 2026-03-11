# PHASE5_METRIC_MAP.md

## Objective
Map Phase 5 gate criteria to measurable evidence fields, source artifacts, and expected computation semantics.

## Phase 4-derived baseline signals
- Leakage: `input=966`, `survivors=420`, `LOW_SUPPORT=546`
- Support quality: `315/420 n<10`, `399/420 n<20`
- Robustness aggregate: `ROBUST=1935`, `BORDERLINE=315` (grid-level)
- Simulation headline: `rows=200`, `positive=200`, `median_roi=0.0248`
- Continuity gap: `sim IDs 200 vs opt IDs 150` (50 orphan)

---

## Metric Families

### F1. Truth & Integrity
| Field | Definition | Source | Criterion |
|---|---|---|---|
| `settlement_linkage_coverage` | linked resolved rows / evaluated rows | `RESOLVED_SETTLEMENT_LINKAGE_VALIDATION_REPORT.md` | C1 |
| `linkage_quality` | deterministic join quality label | same | C1 |
| `proxy_outcome_used` | boolean for placement scoring path | decision packet + scoring config | C1 |

### F2. Leakage & Support
| Field | Definition | Source | Criterion |
|---|---|---|---|
| `input_count` | strategy rows before leakage | `LEAKAGE_FILTER_REPORT.md` | C2 |
| `survivor_count` | post-leakage survivors | same | C2 |
| `survivor_ratio` | survivor_count / input_count | derived | C2 |
| `survivors_n_ge_10` | survivors with n>=10 | strategy eval table | C2 |
| `survivors_n_ge_20` | survivors with n>=20 | strategy eval table | C2 |
| `low_support_exclusion_count` | LOW_SUPPORT exclusions | leakage report | C2 |

### F3. Signal Breadth & Generalization
| Field | Definition | Source | Criterion |
|---|---|---|---|
| `top_decile_bucket_count` | #condition buckets represented in top decile | strategy grid outputs | C3 |
| `max_bucket_share` | max share of shortlist from one bucket | derived | C3 |
| `bucket_degradation_pct` | perf drop best vs next bucket | derived | C3 |
| `volume_bucket_concentration` | share in `volume_min=0` bucket | strategy grid | C3 |

### F4. Robustness Quality
| Field | Definition | Source | Criterion |
|---|---|---|---|
| `shortlist_robust_pct` | shortlist IDs classed ROBUST / shortlist total | robustness report + ID map | C4 |
| `shortlist_borderline_pct` | shortlist IDs classed BORDERLINE / shortlist total | same | C4 |
| `shortlist_unrealistic_count` | shortlisted IDs classed unrealistic | same | C4 |

### F5. Continuity (Optimization ↔ Simulation)
| Field | Definition | Source | Criterion |
|---|---|---|---|
| `sim_ids_total` | unique strategy IDs in simulator decision set | simulator output | C5 |
| `opt_ids_total` | unique strategy IDs in optimization/robustness set | optimization output | C5 |
| `linked_ids` | IDs with canonical one-to-one mapping | continuity table | C5 |
| `opt_sim_coverage_pct` | linked_ids / sim_ids_total | derived | C5 |
| `orphan_sim_ids` | simulated IDs lacking optimization linkage | continuity table | C5 |

### F6. Simulation Risk/Return
| Field | Definition | Source | Criterion |
|---|---|---|---|
| `median_roi` | median simulated ROI | `REALISTIC_PROFIT_SIMULATOR_REPORT.md` + detailed table | C6 |
| `p10_roi` | 10th percentile ROI | simulator detail | C6 |
| `max_drawdown` | max drawdown over scenario set | simulator detail | C6 |
| `positive_rate` | positive rows / total rows | simulator report | C6 |
| `exposure_concentration` | top-k share of PnL/exposure | simulator detail | C6 |

### F7. Transferability/Coverage
| Field | Definition | Source | Criterion |
|---|---|---|---|
| `resolved_category_coverage` | categories represented in resolved eval | universe/eval reports | C7 |
| `regime_coverage` | regimes represented above min support | strategy/signal reports | C7 |
| `live_resolved_consistency` | consistency flag for key coverage/depth counts | cross-artifact reconciliation table | C7 |
| `contradiction_count` | unresolved artifact contradictions | gate memo | C7 |

### F8. Governance Documentation Completeness
| Field | Definition | Source | Criterion |
|---|---|---|---|
| `criteria_table_complete` | C1–C8 all present | final decision memo | C8 |
| `evidence_fields_complete` | metric fields populated with values | final decision memo | C8 |
| `final_reasoning_complete` | minimum narrative standard met | final decision memo | C8 |

---

## Criterion-to-Outcome Trace Matrix

| Criterion | Fail consequence |
|---|---|
| C1 | immediate `TERMINAL_NO_TRADE` |
| C2 | immediate `TERMINAL_NO_TRADE` |
| C3 | blocks approval; may allow shortlist |
| C4 | blocks approval; may allow shortlist |
| C5 | immediate `TERMINAL_NO_TRADE` |
| C6 | blocks approval; may allow shortlist |
| C7 | blocks approval; may allow shortlist |
| C8 | immediate `TERMINAL_NO_TRADE` |

---

## Phase 4 → Phase 5 continuity requirements (explicit)
1. Canonical strategy ID contract shared across optimization grid, leakage survivors, and simulator rows.
2. Shortlist extraction must occur **after** leakage filtering and support checks.
3. Robustness labels consumed at ID-level, not only aggregate class counts.
4. Simulation metrics used for gate must be attached only to linked IDs (no orphan carry-through).
5. Final decision memo must include machine-readable criterion status table + human narrative.

---

## Minimum machine-readable decision payload (recommended)
```json
{
  "terminal_decision": "SHORTLIST_STRONGER_BUT_NOT_APPROVED",
  "criteria": {
    "C1": {"status": "PASS", "fields": {}},
    "C2": {"status": "FAIL", "fields": {}},
    "C3": {"status": "FAIL", "fields": {}},
    "C4": {"status": "PASS", "fields": {}},
    "C5": {"status": "FAIL", "fields": {}},
    "C6": {"status": "PASS", "fields": {}},
    "C7": {"status": "FAIL", "fields": {}},
    "C8": {"status": "FAIL", "fields": {}}
  }
}
```