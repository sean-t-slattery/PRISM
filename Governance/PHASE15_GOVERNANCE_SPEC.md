# PHASE15_GOVERNANCE_SPEC.md

## Phase 15 — Provenance Adjudication and Evaluation Framework Rebuild

### Objective
Resolve lineage ambiguity and rebuild strategy evaluation so that it is leakage-safe, time-balanced, realistic under the $300 regime, and fallback-free.

### Mandatory requirements
1. Produce one authoritative provenance adjudication that states:
   - canonical evaluation/paper-desk run
   - upstream inputs actually used
   - whether fallback was used
   - whether fallback has now been eliminated
   - which outputs are valid
   - which outputs are superseded
2. Hard-disable or hard-fail silent fallback in canonical evaluation/paper-desk paths.
3. Rebuild evaluation framework using two market buckets:
   - aligned with existing pulls
   - non-aligned with existing pulls
4. Pull new data from both buckets.
5. Ensure evaluation horizon aligns with training horizon on Kalshi.
6. Inside usable post-leakage region, split into equal time-ordered halves:
   - historical/replay half
   - forward/paper half
7. Preserve leakage split ordering:
   - canonical universe build
   - leakage-safe split
   - equal historical/forward split within permitted region
8. Evaluate each strategy across:
   - aligned vs non-aligned
   - historical-half vs forward-half
   - YES vs NO
   - fee/slippage sensitivity
   - $300 viability
   - replay dependence
   - market-family concentration
   - contract-price bucket performance
9. Build provenance/freshness automation to catch mixed-lineage runs.

### Required deliverables
- PHASE15_PROVENANCE_ADJUDICATION.md
- PHASE15_CANONICAL_RUN_LINEAGE_INDEX.csv
- PHASE15_FALLBACK_DISABLE_REPORT.md
- PHASE15_EVALUATION_FRAMEWORK_SPEC.md
- PHASE15_POSTERIOR_LEAKAGE_AND_TIME_SPLIT_POLICY.md
- PHASE15_ALIGNED_MARKET_PULL_REPORT.md
- PHASE15_NONALIGNED_MARKET_PULL_REPORT.md
- PHASE15_TRAINING_EVAL_HORIZON_ALIGNMENT_REPORT.md
- PHASE15_EVALUATION_COHORTS_INDEX.csv
- PHASE15_PROVENANCE_AUTOMATION_SPEC.md
- PHASE15_DELEGATION_LEDGER.md

### Minimum success criteria
- exactly one canonical evaluation lineage
- no silent fallback
- balanced historical/forward evaluation halves
- leakage protections preserved
- aligned and non-aligned cohorts represented
- training/evaluation alignment documented per strategy family

### Hard constraints
- paper-only; no live trades
- director must delegate substantive implementation across verticals
- no downstream rerun trusted until balanced/leakage-safe/fallback-free criteria are met
