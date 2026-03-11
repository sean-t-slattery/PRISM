# REMEDIATION BLOCK D — RISK CONTROL AUDIT (Paper-Only)

## Scope
Validate whether Block B $300 risk controls are **actually enforced** in Stage10 paper-desk run logic and reflected in canonical artifacts.

Policy constraints audited:
- Capital base = **$300**
- Reserve cash floor = **$180**
- Max concurrent open positions = **4**

Policy sources:
- `Phase 7/PHASE7_PNL_ASSUMPTIONS_TABLE.csv` (P7_A1, P7_A9, P7_A17)
- `Phase 7/PHASE7_CAPITAL_REBASE_PLAN.md` (guardrails binding)

---

## Finding (pre-remediation state)
The prior Stage10 implementation did not explicitly encode Block B reserve/concurrency controls:
- no `reserve_cash_floor_usd` / `max_concurrent_positions` config fields,
- immediate per-trade settlement flow (open-position concurrency not represented),
- no explicit reserve-floor or concurrency checks in validation dashboard.

Result: constraints were *assumed by affordability*, not auditable as binding controls.

---

## Remediation applied (minimal, repo-native)
Updated:
- `src/prism_director/stage10/paper_desk.py`
- `scripts/run_phase10_paper_desk.py`

Control enforcement added:
1. Config-level controls:
   - `reserve_cash_floor_usd=180.0`
   - `max_concurrent_positions=4`
   - `settlement_lag_trades=4` (to make open-position concurrency stateful/auditable)
2. Trade admission guards:
   - block on `len(open_positions) >= max_concurrent_positions`
   - block if projected post-trade cash would breach reserve floor
3. Artifact-level auditability:
   - `trade_journal.csv` now includes `open_positions_after` and `reserve_floor_usd`
   - `validation_dashboard.json` now includes `risk_controls`, `max_open_positions_observed`, `reserve_floor_breaches`, and checks:
     - `reserve_floor_respected`
     - `max_concurrency_respected`

---

## Rerun + Canonical artifact refresh
Reran Stage10 paper desk:
- command: `python3 scripts/run_phase10_paper_desk.py --run-id STAGE3C_20260306T054554Z --capital 300 --max-contracts 25 --replay-fraction 0.7 --reserve-floor 180 --max-concurrent 4 --settlement-lag 4`
- output root: `runs/STAGE3C_20260306T054554Z/stage10_paper_desk`

Promoted refreshed outputs to canonical Phase 10 artifacts:
- `Phase 10/PHASE10_REPLAY_REPORT.md`
- `Phase 10/PHASE10_TRADE_JOURNAL.csv`
- `Phase 10/PHASE10_PNL_ATTRIBUTION_REPORT.json`
- `Phase 10/PHASE10_RECONCILIATION_REPORT.json`
- `Phase 10/PHASE10_VALIDATION_DASHBOARD.json`
- `Phase 10/PHASE10_DELEGATION_LEDGER.json`

---

## Audit result
**PASS** — Block B $300 sizing/reserve/concurrency controls are now explicitly enforced and auditable in Stage10 and canonical Phase 10 artifacts.

Evidence table:
- `REMEDIATION_BLOCK_D_RISK_CONTROL_EVIDENCE.csv`

Key observed values (post-remediation run):
- starting capital: `300.0`
- reserve floor configured: `180.0`
- minimum observed `cash_after`: `212.5` (no reserve breach)
- max observed open positions: `4`
- dashboard checks: `reserve_floor_respected=true`, `max_concurrency_respected=true`
