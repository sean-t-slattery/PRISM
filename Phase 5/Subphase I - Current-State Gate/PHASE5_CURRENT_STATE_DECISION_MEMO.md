# PHASE5 Current-State Decision Memo

## Exact Current Terminal Outcome
**`TERMINAL_NO_TRADE` (authoritative current state).**

Deployment authorization: **NO**.

## Why this is terminal right now
The current gate state contains hard-blocking failures under `PHASE5_GATE_SPEC_V2.md`:
1. **C2 = FAIL (RED hard fail)** from support viability metrics (survivor ratio and n-threshold pass rates below RED floors).
2. **C5 = FAIL (hard continuity fail)** from optimization↔simulation chain incompleteness (`INVALID_CONTINUITY_INCOMPLETE`).

Either condition alone blocks placement; both are currently active.

## C1–C8 authoritative status snapshot
- **C1 PASS** — fresh, based on deterministic settlement linkage coverage (99.09%) and no proxy outcome usage in resolved scoring.
- **C2 FAIL (RED)** — provisional carry-forward for support-depth distribution pending refreshed post-expansion survivor table.
- **C3 FAIL** — provisional carry-forward; V3 bucket diagnostic artifact not currently generated.
- **C4 PASS\*** — provisional carry-forward; no dedicated shortlist-level C4 table in current Phase-5 dataset.
- **C5 FAIL** — fresh continuity V2 recomputation; 200 sim / 150 linked / 50 orphan; full-chain completeness false.
- **C6 PASS\*** — provisional carry-forward from linked-only ROI refresh; drawdown/concentration policy fields still missing in gate table outputs.
- **C7 FAIL** — mixed fresh+provisional; expansion breadth improved in family count, but transferability minima/consistency closure not proven.
- **C8 PASS** — fresh; this packet is fully completed with criterion evidence and reasoning.

Canonical per-criterion evidence row set: `C1_C8_CURRENT_STATE_EVIDENCE_TABLE.csv`.

## Repaired evidence priority used in this packet
Primary sources applied first:
- Continuity repair V2: `CONTINUITY_AUDIT_PHASE5_V2.md`, `SIMULATION_COVERAGE_REPORT_V2.csv`, `OPT_TO_SIM_ID_MAP_V2.csv`, `CONTINUITY_REPAIR_MEMO.md`
- Resolved expansion V2: `RESOLVED_MARKET_EXPANSION_PLAN_V2.md`, `RESOLVED_EXPANSION_DELTA_REPORT.md`, `DATASET_LINEAGE_REPORT_V2.md`
- Finite-sample enforcement policy: `FINITE_SAMPLE_RELIABILITY_NOTE.md`
- Current visuals where available: V1, V2, V5, V8 in `Phase 5/Diagnostics/`

## Blocking dependencies to clear before reopening gate
1. Refresh C2 on current expanded universe with finite-sample-compliant interval methods and explicit survivor n-threshold table.
2. Eliminate C5 incompleteness by producing full tested→optimized→simulated continuity for decision universe.
3. Generate missing visual/metric artifacts for C3/C4/C6/C7 (V3, V4, V6, V7 and associated numeric tables).
4. Re-run and re-sign full C1–C8 packet after dependencies close.
