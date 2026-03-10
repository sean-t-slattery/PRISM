# TRADE_PLACEMENT_PHASE5_TEMPLATE.md

## Document Control
- Run ID:
- Date/Time:
- Decision Owner(s): PRISM Research + PRISM Backtesting & Risk + PRISM Documentation
- Governance Reviewer:
- Terminal Decision: `TERMINAL_NO_TRADE | SHORTLIST_STRONGER_BUT_NOT_APPROVED | TRADE_PLACEMENT_APPROVED`

---

## 1) Executive Decision
- Final terminal decision:
- One-sentence rationale:
- Is deployment authorized? `YES/NO`
- If NO, is shortlist retained? `YES/NO`

---

## 2) Criterion-by-Criterion Gate Table (C1–C8)

| Criterion | Status (PASS/FAIL) | Severity (HARD/SOFT) | Metric fields | Observed values | Threshold | Evidence artifact(s) |
|---|---|---|---|---|---|---|
| C1 Label Integrity |  | HARD | `settlement_linkage_coverage`, `linkage_quality`, `proxy_outcome_used` |  | >=95%, deterministic, false |  |
| C2 Leakage/Support |  | HARD | `input_count`, `survivor_count`, `survivor_ratio`, `survivors_n_ge_10`, `survivors_n_ge_20` |  | >=60%, >=85%, >=70% |  |
| C3 Signal Breadth |  | SOFT | `top_decile_bucket_count`, `max_bucket_share`, `bucket_degradation_pct` |  | >=2, <=70%, <=35% |  |
| C4 Robustness Quality |  | SOFT | `shortlist_robust_pct`, `shortlist_borderline_pct`, `shortlist_unrealistic_count` |  | >=80%, <=10%, =0 |  |
| C5 Opt→Sim Continuity |  | HARD | `sim_ids_total`, `opt_ids_total`, `linked_ids`, `orphan_sim_ids` |  | 100% linked, 0 orphan |  |
| C6 Sim Risk-Return |  | SOFT | `median_roi`, `p10_roi`, `max_drawdown`, `concentration_exposure` |  | >0, >=0, policy pass |  |
| C7 Transferability |  | SOFT | `resolved_category_coverage`, `regime_coverage`, `live_resolved_consistency` |  | policy minima |  |
| C8 Documentation |  | HARD | `criteria_table_complete`, `evidence_fields_complete`, `final_reasoning_complete` |  | true,true,true | this document |

---

## 3) Hard-Fail Summary
List every failed hard criterion with explicit value evidence.

- Hard fail #1:
  - Criterion:
  - Observed:
  - Required:
  - Artifact reference:
  - Why this forces no-trade:

---

## 4) Shortlist Quality Block (required for NON-APPROVED and APPROVED)
- Shortlisted strategy IDs:
- Shared regime dependence:
- Support distribution (n):
- Robustness class mix:
- Continuity status to optimization/simulation:

---

## 5) Continuity Appendix (required)

### 5.1 Canonical ID Map
| sim_strategy_id | opt_strategy_id | signal_id | leakage_survivor | robust_class | comments |
|---|---|---|---|---|---|

### 5.2 Coverage Stats
- Sim IDs total:
- Opt IDs total:
- Linked IDs:
- Coverage %:
- Orphan sim IDs (count + list):

---

## 6) Visual Diagnostics Checklist (required)
Mark each attached figure as included/not included.

- [ ] V1 Leakage Funnel + support histogram
- [ ] V2 Support ECDF and n-threshold overlays
- [ ] V3 Performance by volume/uncertainty/edge buckets
- [ ] V4 Robustness-class heatmap (opt grid)
- [ ] V5 Opt→Sim Sankey/coverage matrix
- [ ] V6 Sim ROI distribution + downside panel
- [ ] V7 Transferability coverage map
- [ ] V8 Criteria outcome dashboard (C1–C8)

---

## 7) Final Reasoning Standard (minimum narrative)
Must include all:
1. Why the chosen terminal decision is logically implied by C1–C8 statuses.
2. Why strong local maxima (if any) are insufficient or sufficient under breadth/continuity rules.
3. Explicit contradiction handling (if artifacts disagree, explain resolution).
4. Explicit next action set:
   - If TERMINAL_NO_TRADE: blockers + reopening conditions
   - If SHORTLIST: required evidence to move to approval
   - If APPROVED: deployment constraints and risk guardrails

---

## 8) Sign-off
- Research owner sign-off:
- Backtesting & risk owner sign-off:
- Documentation owner sign-off:
- Director governance sign-off:
- Timestamp: