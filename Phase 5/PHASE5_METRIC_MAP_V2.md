# PHASE5_METRIC_MAP_V2

## Purpose
Role map for Phase 5 gate metrics with explicit tagging by:
- **Descriptive** (what happened),
- **Inferential** (uncertainty/significance/reliability),
- **Gate-enforcement** (direct threshold decision input),
- **Load-bearing vs supportive** status.

## Alignment Sources
- `PHASE5_METRIC_MAP.md` and `PHASE5_GATE_SPEC.md` (prior draft)
- `PHASE4_TRADE_PLACEMENT_POSTMORTEM.md`
- `PHASE_4_ALPHA_RESEARCH_BRIEFING.md`
- `CONTINUITY_AUDIT_PHASE5.md`
- `experiments_tierA.md`
- `src/capopm/experiments/audit_contracts.py`
- `src/capopm/experiments/schema_contract.py`

Availability note:
- `AGENTS_EMPIRICAL.md` missing at root; fallback used: `AGENTS_EMPIRICAL_LEGACY.md` content + Tier A contracts.

---

## Metric Role Taxonomy
- **Descriptive:** raw counts, rates, observed distributions.
- **Inferential:** CIs/credible intervals, exact tests, bootstrap intervals, corrected p-values.
- **Gate-enforcement:** directly used in C1–C8 PASS/FAIL logic.
- **Load-bearing:** can change terminal decision by itself (or with hard criteria).
- **Supportive:** context/diagnostic, cannot alone authorize approval.

---

## Criterion-level Metric Map

| Criterion | Metric | Descriptive | Inferential | Gate-enforcement | Load-bearing? | Notes |
|---|---|---:|---:|---:|---:|---|
| C1 | settlement_linkage_coverage | Y | N | Y | **Y** | Hard integrity floor |
| C1 | linkage_quality | Y | N | Y | **Y** | Deterministic join requirement |
| C1 | proxy_outcome_used | Y | N | Y | **Y** | Boolean hard block |
| C2 | survivor_ratio | Y | N | Y | **Y** | Band rule (GREEN/AMBER/RED) |
| C2 | P(n>=10), P(n>=20) | Y | Y | Y | **Y** | Must include interval estimate under finite-sample policy |
| C2 | low_support_exclusion_count | Y | N | N | N | Diagnostic only |
| C3 | top_decile_bucket_count | Y | N | Y | Y | Breadth gate primitive |
| C3 | max_bucket_share | Y | N | Y | Y | Concentration gate primitive |
| C3 | bucket_degradation_pct | Y | Y | Y | Y | Needs interval when near threshold |
| C4 | shortlist_robust_pct | Y | Y | Y | Y | Shortlist-level not grid-aggregate |
| C4 | shortlist_borderline_pct | Y | Y | Y | Y | Thresholded quality control |
| C4 | shortlist_unrealistic_count | Y | N | Y | Y | Zero tolerance |
| C5 | opt_sim_coverage_pct | Y | N | Y | **Y** | Hard continuity constraint |
| C5 | orphan_sim_ids | Y | N | Y | **Y** | Hard fail if >0 |
| C5 | mapping cardinality violations | Y | N | Y | **Y** | Hard fail if any |
| C6 | median_roi | Y | Y | Y | Y | Must include CI/credible interval |
| C6 | p10_roi | Y | Y | Y | Y | Tail safety metric |
| C6 | max_drawdown | Y | N | Y | Y | Policy cap metric |
| C6 | exposure_concentration | Y | N | Y | Y | Policy cap metric |
| C7 | resolved_category_coverage | Y | N | Y | Y | Breadth floor |
| C7 | regime_coverage | Y | N | Y | Y | Breadth floor |
| C7 | live_resolved_consistency | Y | N | Y | Y | Contradiction control |
| C7 | contradiction_count | Y | N | Y | Y | Must be zero for PASS |
| C8 | criteria_table_complete | Y | N | Y | **Y** | Governance hard requirement |
| C8 | evidence_fields_complete | Y | N | Y | **Y** | Governance hard requirement |
| C8 | final_reasoning_complete | Y | N | Y | **Y** | Governance hard requirement |

---

## Inference Method Requirements by Metric Class

### A) Binary/proportion metrics in thin support (examples: P(n>=10), dominance rates, coverage rates)
- Allowed: exact binomial intervals/tests (Clopper-Pearson / mid-P), beta-binomial credible intervals, bootstrap proportion CI.
- Not allowed as sole method: normal approximation/Wald-only inference when cell counts are small or probabilities near 0/1.

### B) Continuous performance deltas (examples: Brier/log deltas, median ROI differences)
- Allowed: paired bootstrap CI, Wilcoxon signed-rank, paired t-test as secondary diagnostic.
- Required for multi-metric sweeps: multiplicity correction (Holm preferred; Bonferroni acceptable).

### C) Extreme tails / quantiles (examples: p10 ROI under sparse rows)
- Allowed: bootstrap quantile CI or Bayesian posterior intervals.
- Not allowed: Gaussian-only quantile SE approximations in sparse regimes.

### D) Hard integrity metrics (C1/C5/C8)
- Treated as deterministic contracts; no inferential override permitted.

---

## Gate-Enforcement Priority Stack
1. **Integrity hard constraints:** C1, C5, C8 (load-bearing hard).
2. **Support sufficiency:** C2 banded rule (load-bearing; RED hard).
3. **Generalization/quality:** C3, C4, C7.
4. **Deployability economics:** C6.
5. **Final finite-sample overlay:** can only maintain or downgrade, never upgrade.

---

## Decision Interaction Rules
- Supportive metrics cannot upgrade a fail to pass.
- Inferential uncertainty overlapping threshold boundary triggers conservative classification:
  - If interval straddles critical hard boundary -> treat as fail (or AMBER for C2 where applicable).
- A criterion passes only if both point estimate and required reliability method agree with pass status.

---

## Minimal Machine-Readable Extension (recommended)
```json
{
  "criteria": {
    "C2": {
      "status": "AMBER",
      "point_estimates": {"survivor_ratio": 0.52, "p_n_ge_10": 0.81, "p_n_ge_20": 0.66},
      "intervals": {
        "p_n_ge_10": {"method": "clopper_pearson", "low": 0.76, "high": 0.85},
        "p_n_ge_20": {"method": "beta_credible", "low": 0.60, "high": 0.71}
      },
      "gate_effect": "BLOCK_APPROVAL_ALLOW_SHORTLIST"
    }
  }
}
```
