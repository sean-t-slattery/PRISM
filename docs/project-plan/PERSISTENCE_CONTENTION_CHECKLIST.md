# PRISM / PRISM-KALSHI Persistence & Contention Checklist

_Last updated: 2026-04-24 (truth-hardening: fresh Phase 19 adjudication)_

This checklist keeps the existing Phase 19 state/restart/contention harnesses as a first-class verification surface.
It distinguishes command-backed current evidence from merely defined commands so the status board and verification matrix do not over-claim.

## What this checklist is for
Use it to verify that the PRISM-KALSHI state path remains honest under:
- clean startup,
- restart / resume,
- scenario replay,
- malformed or adversarial state,
- and true multiprocess contention.

## Current execution freshness

| Harness | Current status | Fresh artifact-backed execution in the current status surface? |
|---|---|---|
| `python3 scripts/phase19/run_phase19_state_reconcile.py --reset` | **PASS** | **Yes** — rerun on 2026-04-24; `runs/phase19_state/reconciliation_report.json` now reports `status = PASS` and `mismatch_count = 0`. |
| `python3 scripts/phase19/run_phase19_validation_scenarios.py` | **PASS** | **Yes** — rerun on 2026-04-24; `Phase 19/PHASE19_VALIDATION_EXPANDED_RESULTS.md` records three passing scenarios with aggregate mismatch count `0`. |
| `python3 scripts/phase19/run_phase19_adversarial_scenarios.py` | **PASS** | **Yes** — rerun on 2026-04-24; `runs/phase19_state/adversarial/summary.json` reports `all_pass = true` across six adversarial scenarios. |
| `python3 scripts/phase19/run_phase19_multiprocess_contention.py` | **PASS** | **Yes** — rerun on 2026-04-24; `runs/phase19_state/contention/summary.json` reports `all_pass = true` across five contention scenarios. |

## Current harnesses

### 1) Baseline state reconcile demo
- **Command:** `python3 scripts/phase19/run_phase19_state_reconcile.py --reset`
- **Expected evidence:** artifacts under `runs/phase19_state/` plus a reconcile summary with `status = PASS` and `mismatch_count = 0`.
- **Use when:** confirming the basic persistent-state path still works end to end from a clean state root.
- **Current anchor:** `runs/phase19_state/reconciliation_report.json`

### 2) Validation scenario pack
- **Command:** `python3 scripts/phase19/run_phase19_validation_scenarios.py`
- **Expected evidence:** validation artifacts covering restart / replay style scenarios.
- **Use when:** checking that the repo still handles the documented happy-path and restart-adjacent scenarios.
- **Current anchors:**
  - `Phase 19/PHASE19_VALIDATION_EXPANDED_RESULTS.md`
  - `runs/phase19_state/scenarios/*/scenario_result.json`

### 3) Adversarial scenario pack
- **Command:** `python3 scripts/phase19/run_phase19_adversarial_scenarios.py`
- **Expected evidence:** artifacts showing how the state path reacts to malformed or hostile inputs.
- **Use when:** testing the fail-closed side of persistent-state handling.
- **Current anchor:** `runs/phase19_state/adversarial/summary.json`

### 4) True multiprocess contention harness
- **Command:** `python3 scripts/phase19/run_phase19_multiprocess_contention.py`
- **Expected evidence:**
  - `Phase 19/PHASE19_MULTIPROCESS_CONTENTION_RESULTS.csv`
  - `runs/phase19_state/contention/summary.json`
- **Use when:** checking lock discipline, dedupe behavior, and stale-state handling under simultaneous writers.
- **Current anchors:**
  - `runs/phase19_state/contention/summary.json`
  - `Phase 19/PHASE19_MULTIPROCESS_CONTENTION_RESULTS.md`

## Checklist
- [x] Run the baseline reconcile demo from a clean writable state root.  
  2026-04-24: reran `python3 scripts/phase19/run_phase19_state_reconcile.py --reset`; `runs/phase19_state/reconciliation_report.json` reports **PASS** with `mismatch_count = 0`.
- [x] Run the validation scenario pack and record the main artifact locations.  
  2026-04-24: reran `python3 scripts/phase19/run_phase19_validation_scenarios.py`; `Phase 19/PHASE19_VALIDATION_EXPANDED_RESULTS.md` records three passing scenarios and aggregate mismatch count `0`.
- [x] Run the adversarial scenario pack and note any fail-closed expectations that regress.  
  2026-04-24: reran `python3 scripts/phase19/run_phase19_adversarial_scenarios.py`; `runs/phase19_state/adversarial/summary.json` reports six scenarios, `all_pass = true`, `total_mismatch_count = 0`.
- [x] Run the true multiprocess contention harness and capture the CSV + JSON summary paths.  
  2026-04-24: reran `python3 scripts/phase19/run_phase19_multiprocess_contention.py`; `runs/phase19_state/contention/summary.json` reports `all_pass = true`, and `Phase 19/PHASE19_MULTIPROCESS_CONTENTION_RESULTS.md` closes the tested pre-demo blocker.
- [x] Promote the executed rows into `VERIFICATION_MATRIX.md` with honest status updates.
- [x] If any run is blocked by stale state layout or write-path friction, record that as a fresh blocker instead of silently skipping it.

## Scope boundary
These results are strong single-host persistence/contention evidence for the tested scenarios. They are not proof of correctness for distributed storage across hosts.