# PRISM / PRISM-KALSHI Persistence & Contention Checklist

_Last updated: 2026-04-09 (status-hardening slice: persistence freshness surfacing)_

This checklist surfaces the existing Phase 19 state/restart/contention harnesses as a first-class verification surface. It also separates freshly rerun evidence from commands that are only defined on paper so the status board and verification matrix do not over-claim execution freshness.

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
| `python3 scripts/phase19/run_phase19_state_reconcile.py` | **BLOCKED** | **Yes** — rerun on 2026-04-08; emitted `runs/phase19_state/` artifacts but failed reconciliation on `reported.unrealized_pnl` drift (`expected 0.7`, `actual 0.35`). |
| `python3 scripts/phase19/run_phase19_validation_scenarios.py` | **DEFINED** | **No** — command and expected evidence are documented here, but no fresh run is surfaced in the current board/matrix. |
| `python3 scripts/phase19/run_phase19_adversarial_scenarios.py` | **DEFINED** | **No** — command and expected evidence are documented here, but no fresh run is surfaced in the current board/matrix. |
| `python3 scripts/phase19/run_phase19_multiprocess_contention.py` | **DEFINED** | **No** — command and expected evidence are documented here, but no fresh run is surfaced in the current board/matrix. |

## Current harnesses

### 1) Baseline state reconcile demo
- **Command:** `python3 scripts/phase19/run_phase19_state_reconcile.py`
- **Expected evidence:** artifacts under `runs/phase19_state/` plus a current reconcile summary.
- **Use when:** confirming the basic persistent-state path still works end to end.

### 2) Validation scenario pack
- **Command:** `python3 scripts/phase19/run_phase19_validation_scenarios.py`
- **Expected evidence:** validation artifacts covering restart / replay style scenarios.
- **Use when:** checking that the repo still handles the documented happy-path and restart-adjacent scenarios.

### 3) Adversarial scenario pack
- **Command:** `python3 scripts/phase19/run_phase19_adversarial_scenarios.py`
- **Expected evidence:** artifacts showing how the state path reacts to malformed or hostile inputs.
- **Use when:** testing the fail-closed side of persistent-state handling.

### 4) True multiprocess contention harness
- **Command:** `python3 scripts/phase19/run_phase19_multiprocess_contention.py`
- **Expected evidence:**
  - `Phase 19/PHASE19_MULTIPROCESS_CONTENTION_RESULTS.csv`
  - `runs/phase19_state/contention/summary.json`
- **Use when:** checking lock discipline, dedupe behavior, and stale-state handling under simultaneous writers.

## Checklist
- [ ] Run the baseline reconcile demo from a clean writable state root.  
  2026-04-08 slice 3: reran `python3 scripts/phase19/run_phase19_state_reconcile.py`; artifacts were emitted under `runs/phase19_state/`, but reconciliation was **BLOCKED** by `reported.unrealized_pnl` drift (`expected 0.7`, `actual 0.35`, `mismatch_count = 1`).
- [ ] Run the validation scenario pack and record the main artifact locations.
- [ ] Run the adversarial scenario pack and note any fail-closed expectations that regress.
- [ ] Run the true multiprocess contention harness and capture the CSV + JSON summary paths.
- [x] Promote the executed rows into `VERIFICATION_MATRIX.md` with honest status updates.
- [x] If any run is blocked by stale state layout or write-path friction, record that as a fresh blocker instead of silently skipping it.
