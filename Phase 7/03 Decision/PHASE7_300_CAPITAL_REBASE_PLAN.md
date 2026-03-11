# PHASE7_300_CAPITAL_REBASE_PLAN

## Plan Summary
Rebase deployment economics to $300 while preserving Phase 6 whitelist governance and restricted-go boundaries.

## Step Plan
1. Replace economics baseline with Phase7 $300 assumptions.
2. Enforce position sizing policy with price-aware unit conversion and micro-band haircut.
3. Enforce concurrency guardrails (max 4 open, $120 deployed cap).
4. Run whitelist viability check against both:
   - policy-eligibility branch
   - ingestion-throughput branch
5. If throughput trigger breaches threshold, activate ingestion expansion branch with concrete next markets.
6. Keep placement restricted to whitelist core4 unless governance explicitly updates whitelist.

## Trigger Table
- Trigger T1: qualified opportunities <12 over trailing 7 days in core4
  - Action: activate ingestion expansion research feed for rebounds, sgp_crosscategory, threes, blocks, steals
- Trigger T2: realized friction >60 bps round-trip for 3 consecutive sessions
  - Action: reduce base notional from $15 to $10 until stabilized
- Trigger T3: open-position utilization >40% capital for >2 sessions
  - Action: force no-new-entry mode until <25% utilization

## Deliverable Outcome
- Economics model rebased to $300
- Contradictory viability signals reconciled into conditional feasibility
- Restricted-go decision preserved, with explicit contingency path