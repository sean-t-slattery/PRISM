# GATE_THRESHOLD_RATIONALE

## Purpose
Explain and defend each Phase 5 threshold as one of:
1) evidence-backed from Phase 4 artifacts,
2) contract-backed from empirical validation policy,
3) replaced by threshold bands + conservative decision rule when exact point cutoff is not sufficiently justified.

## Source Hierarchy Used
1. Phase 4 evidence artifacts (`PHASE4_TRADE_PLACEMENT_POSTMORTEM.md`, `PHASE_4_ALPHA_RESEARCH_BRIEFING.md`, `CONTINUITY_AUDIT_PHASE5.md`).
2. Existing Phase 5 draft gate/template docs.
3. Empirical validation contracts (`experiments_tierA.md`, `src/capopm/experiments/audit_contracts.py`, schema contract).
4. Fallback because `AGENTS_EMPIRICAL.md` is absent at root: `AGENTS_EMPIRICAL_LEGACY.md`.

---

## Per-criterion Rationale

### C1 (Label Integrity)
**Threshold:** coverage>=95%, deterministic linkage, no proxy outcomes.

**Why this threshold:**
- Phase 4 evidence demonstrates achieved 99.09% linkage with deterministic process. A 95% floor is conservative relative to observed capability and prevents proxy-label contamination.
- This is an epistemic validity condition, not a performance optimization knob.

**Gate implication:** hard fail on any miss.

---

### C2 (Leakage/Support)
**v1 issue:** single hard thresholds existed but lacked finite-sample-aware justification.

**v2 replacement:** GREEN/AMBER/RED bands.
- GREEN: >=0.60 survivor ratio, >=0.85 at n>=10, >=0.70 at n>=20
- AMBER: near-miss regime (research continuation, no approval)
- RED: severe insufficiency (hard fail)

**Why this is justified:**
- Phase 4 observed profile (0.435, 0.25, 0.05) is decisively weak; RED bounds are set so this known failure remains unambiguously terminal.
- Banding prevents brittle overreaction to minor noise while preserving strictness in severe thin-support regions.

**Gate implication:** RED terminal; AMBER blocks approval but allows shortlist.

---

### C3 (Breadth/Concentration)
**Threshold kept:** >=2 top buckets, <=70% dominant bucket share, <=35% degradation.

**Why justified:**
- Postmortem explicitly identifies concentrated performance pocket (volume_min=0). This threshold encodes a minimal anti-concentration condition.
- Exact values are policy-calibrated guardrails rather than theorem constants; thus soft-blocking is appropriate.

**Gate implication:** fail blocks approval only.

---

### C4 (Robustness Quality)
**Threshold partially replaced:** retains >=80/<=10/0 structure, adds conditional band requiring reliability checks.

**Why justified:**
- Existing template and grid language support robust-first selection, but aggregate robust counts were previously misused.
- v2 requires shortlist-level mapping + inferential reliability to avoid aggregate masking.

**Gate implication:** non-pass blocks approval.

---

### C5 (Optimization↔Simulation Continuity)
**Threshold:** 100% linkage, zero orphan IDs.

**Why justified:**
- Phase 4 continuity artifacts explicitly mark incomplete continuity as invalidating decision artifacts.
- This is a governance/traceability contract; any orphan permits unverified strategy passage into deployment scoring.

**Gate implication:** hard fail.

---

### C6 (Simulation Risk/Return)
**v1 issue:** positive median + headline positivity over-weighted.

**v2 replacement:** GREEN/AMBER/RED downside-sensitive bands requiring p10 and concentration checks.

**Why justified:**
- Phase 4 had strong point-performance but still no-go due to broader evidence weaknesses; risk-return must include downside and concentration, not only mean/median.

**Gate implication:** soft-blocking criterion.

---

### C7 (Transferability/Coverage)
**Threshold style:** policy minima + contradiction-free requirement.

**Why justified:**
- Briefing/postmortem contain unresolved cross-artifact contradictions and narrow coverage warnings; therefore contradiction_count=0 becomes a strict pass condition.

**Gate implication:** fail blocks approval.

---

### C8 (Governance Completeness)
**Threshold:** complete criterion table + populated evidence fields + complete reasoning.

**Why justified:**
- Phase 4 decision artifact was verdict-only; governance incompleteness directly caused ambiguity and should be considered invalid decision packaging.

**Gate implication:** hard fail.

---

## Cross-cutting Policy Justifications

1. **Contract coherence over single-metric optimization**
   - Tier A contracts emphasize complete artifact families and paired comparisons, not isolated maxima.

2. **Finite-sample conservatism where support is thin**
   - Threshold decisions near low support must require interval-aware methods.

3. **No overclaiming / no proxy passage**
   - Hard criteria are designed to prevent claim inflation when continuity or truth-label integrity is incomplete.

---

## What changed from v1 to v2
- Added explicit threshold provenance and policy logic.
- Replaced brittle single-point cutoffs (where under-justified) with banded decision rules (C2, C6; C4 conditional band).
- Added finite-sample inferential overlay as mandatory for gate validity.
- Explicitly encoded gate implications per criterion.
