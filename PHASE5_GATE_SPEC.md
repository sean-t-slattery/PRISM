# PHASE5_GATE_SPEC.md

## Purpose
Phase 5 Sub-phase A gate redesign specification for terminal trade posture decisions, using Phase 4 artifact evidence and explicit criterion-to-metric mapping.

## Inputs (Phase 4 baseline)
- `PHASE4_TRADE_PLACEMENT_POSTMORTEM.md`
- `PHASE_4_ALPHA_RESEARCH_BRIEFING.md`
- `PHASE_4_FINAL_REPORT.md`
- `TRADE_PLACEMENT_GATE_DECISION.md`
- `LEAKAGE_FILTER_REPORT.md`
- `STRATEGY_GRID_EVALUATION_REPORT.md`
- `STRATEGY_OPTIMIZATION_AND_ROBUSTNESS_REPORT.md`
- `REALISTIC_PROFIT_SIMULATOR_REPORT.md`
- `SIGNAL_GRID_EVALUATION_REPORT.md`
- `RESOLVED_SCOPE_GATE_DECISION.md`
- `RESOLVED_SETTLEMENT_LINKAGE_VALIDATION_REPORT.md`

## Terminal Outcomes (mutually exclusive)
1. **TERMINAL_NO_TRADE**
2. **SHORTLIST_STRONGER_BUT_NOT_APPROVED**
3. **TRADE_PLACEMENT_APPROVED**

Decision rule: evaluate criteria C1–C8 in order. Any hard-fail criterion marked `REJECT_HARD` forces `TERMINAL_NO_TRADE` unless overridden by governance exception (not allowed by default). If no hard fail but one or more approval-critical criteria fail, return `SHORTLIST_STRONGER_BUT_NOT_APPROVED`. Approve only when all approval-critical criteria pass.

---

## Criteria Set

### C1. Label Integrity & Evaluation Truth (REJECT_HARD)
**Requirement:** Placement-facing scoring uses settlement-grounded truth; no proxy-only final scoring.

**Pass conditions**
- Settlement linkage coverage for evaluated set >= 95%
- Deterministic linkage quality present
- Proxy-only outcomes are excluded from final approval scoring set

**Phase 4 evidence baseline**
- `RESOLVED_SETTLEMENT_LINKAGE_VALIDATION_REPORT.md`: 99.09% resolved registry coverage (positive)
- `PHASE_4_ALPHA_RESEARCH_BRIEFING.md`: strict live/resolved separation required

### C2. Leakage/Support Viability (REJECT_HARD)
**Requirement:** Candidate universe must retain sufficient support after leakage filters.

**Pass conditions**
- Leakage survivor ratio >= 60%
- Survivor count with `n >= 20` >= 70% of survivors
- Survivor count with `n >= 10` >= 85% of survivors

**Phase 4 evidence baseline**
- `LEAKAGE_FILTER_REPORT.md`: Input 966, Survivors 420 (43.5% < threshold)
- Postmortem: 315/420 with n<10; 399/420 with n<20 (hard failure)

### C3. Signal Breadth / Non-Concentration
**Requirement:** Candidate strength cannot be confined to a single narrow regime (e.g., only `volume_min=0`).

**Pass conditions**
- Top-decile strategy performance represented across >= 2 volume buckets
- Median unit ROI degradation from best bucket to next bucket <= 35%
- No single bucket accounts for > 70% of shortlisted candidates

**Phase 4 evidence baseline**
- Postmortem reports concentration in `volume_min=0` pocket (failure)

### C4. Optimization Robustness Quality
**Requirement:** Shortlisted candidates must have robust optimization evidence, not only fragile cells.

**Pass conditions**
- >= 80% of shortlisted strategy IDs map to `ROBUST`
- <= 10% map to `BORDERLINE`
- 0 shortlisted IDs map to `UNREALISTIC`

**Phase 4 evidence baseline**
- Aggregate robust-heavy counts exist, but continuity and support caveats remain

### C5. Optimization-to-Simulation Continuity (REJECT_HARD)
**Requirement:** Every simulation candidate used for placement decision has canonical linkage to optimization evidence.

**Pass conditions**
- Coverage: `sim_strategy_id ∩ opt_strategy_id / sim_strategy_id = 100%`
- One-to-one canonical ID mapping table present
- Zero orphan simulated IDs in final decision set

**Phase 4 evidence baseline**
- Postmortem: 200 simulated rows vs 150 optimization IDs (50 orphan IDs; failure)

### C6. Realistic Simulation Profitability with Risk Controls
**Requirement:** Simulation supports deployability under realistic constraints.

**Pass conditions**
- Median ROI > 0 net of fees/slippage/fill assumptions
- P10 ROI >= 0 for approved subset (or explicit risk waiver)
- Max drawdown and concentration caps within approved policy limits

**Phase 4 evidence baseline**
- `REALISTIC_PROFIT_SIMULATOR_REPORT.md`: 200/200 positive, median_roi=0.0248 (positive headline; insufficient alone)

### C7. Transferability / Coverage Adequacy
**Requirement:** Evidence breadth must support deployment transfer confidence.

**Pass conditions**
- Adequate category/regime diversity in resolved set (documented min counts)
- Live-vs-resolved consistency checks passed for target deployment slice
- No unresolved cross-artifact contradictions on temporal depth/coverage

**Phase 4 evidence baseline**
- Briefing and postmortem cite narrow coverage + unresolved contradictions (failure)

### C8. Governance Documentation Completeness (REJECT_HARD)
**Requirement:** Final gate decision must explicitly map criteria -> metrics -> evidence -> verdict.

**Pass conditions**
- Final decision artifact includes criterion table for all C1–C8
- Each failed criterion includes direct evidence field values and source artifacts
- Final decision includes explicit rationale for terminal posture

**Phase 4 evidence baseline**
- `TRADE_PLACEMENT_GATE_DECISION.md` had verdict only (failure)

---

## Terminal Outcome Logic

### A) TERMINAL_NO_TRADE
Return when any of below is true:
- C1 fails
- C2 fails
- C5 fails
- C8 fails
- or >=2 of (C3,C4,C6,C7) fail with one marked severe

### B) SHORTLIST_STRONGER_BUT_NOT_APPROVED
Return when:
- All hard criteria C1,C2,C5,C8 pass
- At least one of C3,C4,C6,C7 fails
- Candidate subset may be retained for additional research, not deployment

### C) TRADE_PLACEMENT_APPROVED
Return only when:
- C1–C8 all pass
- No unresolved contradictions across required artifacts
- Final approval packet includes required diagnostics bundle and signed reasoning template

---

## Minimum Evidence Bundle Required for Any Terminal Decision
1. Leakage/support table with survivor quality distribution
2. Concentration diagnostics across strategy condition buckets
3. Continuity audit table (optimization IDs vs simulation IDs)
4. Robustness-class distribution for shortlisted IDs
5. Realistic simulation risk-return panel
6. Transferability coverage panel
7. Final gate reasoning document (template-compliant)

## Notes from Phase 4 to Phase 5
Phase 4 established that strong point-performance is not sufficient. Phase 5 gate is explicitly breadth-first and continuity-enforced: no orphan candidates, no proxy-grounded placement scoring, no verdict-only final memo.