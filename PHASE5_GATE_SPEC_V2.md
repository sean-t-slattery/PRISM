# PHASE5_GATE_SPEC_V2

## Scope
Phase 5 gate specification (v2) for terminal trade-placement decisions. This version upgrades v1 by:
1) explicitly justifying each threshold from Phase 4 evidence and contract logic,
2) replacing ungrounded point cutoffs with threshold bands + decision rules where needed,
3) adding finite-sample reliability constraints as gate-enforcement conditions.

## Alignment Sources
Primary:
- `PHASE4_TRADE_PLACEMENT_POSTMORTEM.md`
- `PHASE_4_ALPHA_RESEARCH_BRIEFING.md`
- `CONTINUITY_AUDIT_PHASE5.md`
- `PHASE5_GATE_SPEC.md` (prior draft)
- `PHASE5_METRIC_MAP.md` (prior draft)
- `TRADE_PLACEMENT_PHASE5_TEMPLATE.md`
- `experiments_tierA.md`
- `src/capopm/experiments/audit_contracts.py`

Availability note:
- `AGENTS_EMPIRICAL.md` is not present at workspace root.
- Fallback used: `AGENTS_EMPIRICAL_LEGACY.md` (contains authoritative empirical contract content), plus Tier A and audit contract files above.

---

## Terminal Outcomes
- `TERMINAL_NO_TRADE`
- `SHORTLIST_STRONGER_BUT_NOT_APPROVED`
- `TRADE_PLACEMENT_APPROVED`

## Enforcement Philosophy
- Hard integrity failures (truth label, continuity, governance completeness) are non-negotiable.
- Empirical quality dimensions (support, breadth, robustness, transferability, risk-return) are assessed using **banded evidence rules** under finite-sample reliability constraints.
- No approval decision may rely on Gaussian-only inference in thin-support or extreme-probability cells.

---

## Criteria C1–C8 (v2)

### C1. Label Integrity & Evaluation Truth (**HARD FAIL**)
**Gate intent:** prevent proxy-label deployment claims.

**Metrics:**
- `settlement_linkage_coverage`
- `linkage_quality`
- `proxy_outcome_used`

**Decision rule:**
- PASS only if all hold:
  - coverage >= 95%
  - linkage quality deterministic/documented
  - proxy_outcome_used = false for final placement scoring
- Else FAIL_HARD.

**Threshold rationale:**
- Phase 4 reported 99.09% registry linkage and explicit live/resolved separation; gate keeps a strict floor below observed best-case while preserving operational tolerance.

**Gate implication:**
- C1 fail => immediate `TERMINAL_NO_TRADE`.

---

### C2. Leakage/Support Viability (**HARD FAIL with banded policy**) 
**Gate intent:** avoid overconfident decisions from thin-support survivors.

**Metrics:**
- `survivor_ratio`
- `P(n>=10)` among survivors
- `P(n>=20)` among survivors

**Decision bands:**
- **GREEN (pass):** survivor_ratio >= 0.60 AND P(n>=10) >= 0.85 AND P(n>=20) >= 0.70
- **AMBER (research-only):** survivor_ratio in [0.45, 0.60) OR either support probability misses by <=0.10
- **RED (hard fail):** survivor_ratio < 0.45 OR P(n>=10) < 0.70 OR P(n>=20) < 0.50

**Rule:**
- GREEN => PASS
- AMBER => FAIL (soft, shortlist allowed)
- RED => FAIL_HARD

**Threshold rationale:**
- Phase 4 observed survivor_ratio ~0.435, P(n>=10)=105/420=0.25, P(n>=20)=21/420=0.05 (severe weakness). RED floor set to classify this profile as non-deployable without ambiguity.

**Gate implication:**
- RED => `TERMINAL_NO_TRADE`
- AMBER => blocks approval; may allow shortlist.

---

### C3. Signal Breadth / Non-Concentration (**SOFT BLOCKER**)
**Metrics:**
- `top_decile_bucket_count`
- `max_bucket_share`
- `bucket_degradation_pct`

**Decision rule:**
- PASS if bucket_count >= 2, max_bucket_share <= 0.70, degradation <= 35%.
- Else FAIL_SOFT.

**Rationale:**
- Postmortem explicitly identifies concentration in `volume_min=0`; this criterion operationalizes anti-pocket dependence.

**Gate implication:**
- C3 fail blocks approval, does not alone force terminal no-trade.

---

### C4. Optimization Robustness Quality (**SOFT BLOCKER with reliability overlay**)
**Metrics:**
- `shortlist_robust_pct`
- `shortlist_borderline_pct`
- `shortlist_unrealistic_count`

**Decision bands:**
- PASS: robust>=80%, borderline<=10%, unrealistic=0
- CONDITIONAL_FAIL: robust in [65%,80%) with all finite-sample reliability checks satisfied
- FAIL_SOFT: otherwise

**Rationale:**
- Prior thresholds retained from v1 template, but now tied to shortlist-level (not aggregate-grid) evidence and finite-sample checks.

**Gate implication:**
- Any non-PASS status blocks approval.

---

### C5. Optimization-to-Simulation Continuity (**HARD FAIL**)
**Metrics:**
- `opt_sim_coverage_pct`
- `orphan_sim_ids`
- mapping cardinality violations

**Decision rule:**
- PASS only if coverage=100%, orphan=0, and canonical mapping table exists.
- Else FAIL_HARD.

**Rationale:**
- Phase 4 continuity audit: 200 simulated vs 150 linked (50 orphan; 75% coverage). Hard invalidation policy already documented in continuity artifacts.

**Gate implication:**
- C5 fail => immediate `TERMINAL_NO_TRADE`.

---

### C6. Simulation Risk/Return (**SOFT BLOCKER, downside-sensitive**)
**Metrics:**
- `median_roi`, `p10_roi`, `max_drawdown`, `exposure_concentration`

**Decision bands:**
- GREEN PASS: median_roi>0 AND p10_roi>=0 AND drawdown/concentration within policy
- AMBER FAIL_SOFT: median_roi>0 but p10_roi<0 or concentration near cap
- RED FAIL_SOFT: median_roi<=0 or severe tail-risk breaches

**Rationale:**
- Phase 4 had strong headline (`200/200 positive`, median positive), but governance requires downside and concentration control beyond point-performance.

**Gate implication:**
- Non-GREEN blocks approval; does not independently force terminal no-trade.

---

### C7. Transferability / Coverage Adequacy (**SOFT BLOCKER**) 
**Metrics:**
- `resolved_category_coverage`
- `regime_coverage`
- `live_resolved_consistency`
- `contradiction_count`

**Decision rule:**
- PASS only if coverage minima documented and met, consistency true, contradiction_count=0.
- Else FAIL_SOFT.

**Rationale:**
- Phase 4 briefing/postmortem flagged unresolved cross-artifact contradictions and narrow breadth.

**Gate implication:**
- C7 fail blocks approval.

---

### C8. Governance Documentation Completeness (**HARD FAIL**)
**Metrics:**
- `criteria_table_complete`
- `evidence_fields_complete`
- `final_reasoning_complete`

**Decision rule:**
- PASS only if all true and criterion-to-evidence mapping is explicit.
- Else FAIL_HARD.

**Rationale:**
- Phase 4 final gate artifact was verdict-only; no explicit criterion narrative.

**Gate implication:**
- C8 fail => immediate `TERMINAL_NO_TRADE`.

---

## Terminal Decision Logic (v2)
1. If any HARD criterion in {C1, C5, C8} fails => `TERMINAL_NO_TRADE`.
2. If C2 is RED => `TERMINAL_NO_TRADE`.
3. Else if any of C3/C4/C6/C7 fail OR C2 is AMBER => `SHORTLIST_STRONGER_BUT_NOT_APPROVED`.
4. Approve only if C1..C8 all PASS and finite-sample reliability policy passes for all load-bearing inferential metrics.

---

## Mandatory Finite-Sample Overlay for Gate Validity
Even if threshold statuses are PASS, decision is downgraded to at most `SHORTLIST_STRONGER_BUT_NOT_APPROVED` when:
- any load-bearing metric uses Gaussian-only inference in thin-support/extreme-probability cells,
- interval method is missing where required,
- multiplicity control missing where multiple paired tests are used (Tier A/B convention: Holm/Bonferroni).

This overlay is binding and prevents approval inflation under small-n artifacts.
