# PRISM / PRISM-KALSHI Verification Matrix

_Last updated: 2026-09-05 (credential-free paper-mode contract bundle verification added)_

This file maps current readiness-relevant claims to exact commands, expected artifacts, pass criteria, and honest current status.
It is a verification index, **not** a live-authorization packet.

## Conventions
- Commands assume repo root (`/repo/prism/PRISM`).
- In this runtime, `python3 -m unittest` is the portable test entrypoint; `pytest` is not installed.
- Status values:
  - **PASS** — the command has a dated successful verification note in this file and met the stated pass rule.
  - **DEFINED** — command and artifact expectations are captured, but no dated successful verification run is recorded here yet.
  - **BLOCKED** — the verification command has a dated failing verification note in this file and identifies a real blocker.
- Claims below are only as strong as their cited commands and artifacts.

## Current verification summary

| Verification area | Status | What is currently proven |
|---|---|---|
| Mocked workflow artifact emission | **PASS** | The mock CLI writes the expected `live_kalshi` artifacts and infra snapshot without network access. |
| Isolation / schema / fail-closed decision bundle | **PASS** | Router policy, schema rejection, redaction, offline Kalshi refs bootstrap, connector guardrails, and PRISM decision fail-closed behavior pass in one reproducible unittest bundle. |
| Authenticated production read-only proof | **PASS** | A bounded authenticated production read-only probe was freshly rerun and emitted account/market/orderbook artifacts without opening a general write path. |
| Research artifact integrity | **PASS** | Recursive `artifact_hashes.json` checks matched `summary.json` for 353 result directories in the last recorded verification run. |
| Safety-stop semantics | **PASS** | The fixture-backed reliability monitor demo emitted a `SAFE_STOP` decision that disables strategy output and requires manual reset in the last recorded verification run. |
| Phase 19 persistence / contention harness surface | **PASS** | Fresh baseline, validation, adversarial, and multiprocess contention harnesses all pass with zero reconciliation mismatches in the recorded 2026-04-24 run set. |
| Write-path authority narrowness audit | **PASS** | The audit now finds no unexpected write-capable entrypoints outside the sanctioned PRISM validation runner and connector implementation. |
| DOG×PRISM mock-result ingestion | **PASS** | DOG's paper/mock result is ingested as STOP_OR_REFINE: reciprocal-only matched REST on contract classification and false-pass risk while running faster and producing a more stable representation; no live/write authority is widened. |
| Signal eligibility paper-mode contract | **PASS** | `signal_eligibility_contract.json` exists with a non-authorizing evaluator and negative fixtures proving stale posterior, missing provenance, low confidence, contradictory evidence, and invalid theorem assumption fail closed. |
| Theorem-assumption signal mapping | **PASS** | `theorem_assumption_signal_mapping.json` maps every promoted signal theorem assumption to a named field, required pass value, fail-closed reason, and artifact location. |
| Execution gating paper-mode contract | **PASS** | `execution_gating_contract.json` exists with a non-authorizing evaluator and negative fixtures proving missing artifact id, missing paper approval, default-off mode, no-trade skip, live-write request rejection, order-placement request rejection, and expired paper approval fail closed. |
| Risk throttle paper-mode contract | **PASS** | `risk_throttle_contract.json` exists with a non-authorizing evaluator and negative fixtures proving max notional, size, market-count, concentration, drawdown, stale-data safe stop, confidence-to-position limits, and manual-reset requirements fail closed. |
| Artifact-requirement paper-mode contract | **PASS** | `artifact_requirement_contract.json` and its static evaluator enforce deterministic, hash-checked posterior → decision → paper-execution lineage, immutable retention, current-truth paths, stale-claim review, and live/write rejection. |
| Credential-free paper-mode contract bundle | **PASS** | The bundle runner emits one PASS artifact only when all B1–B7 checks agree and all listed Kalshi credential variables are absent; present credentials fail closed. |

## Verification rows

### 1) Mocked workflow artifact emission
- **Claim surface:** the documented mock-first PRISM-KALSHI workflow is runnable and produces the expected artifact bundle.
- **Command:**
  ```bash
  OUT="$(mktemp -d /tmp/prism_live_verify_XXXXXX)"
  python3 scripts/run_live_kalshi_prism_test.py \
    --markets DEMO1,DEMO2 \
    --max-batches 10 \
    --batch-size 1 \
    --mock \
    --out-root "$OUT"
  find "$OUT" -maxdepth 4 -type f | sort
  ```
- **Expected evidence:**
  - `runs/<run_id>/live_kalshi/summary.json` equivalent under the chosen out root
  - `live_kalshi/metrics_aggregated.csv`
  - `live_kalshi/incidents.jsonl`
  - `live_kalshi/markets/<market_id>/posterior_timeseries.csv`
  - `RUN_NOTE.md` / `run_manifest.json`
- **Pass rule:** command exits `0` and the artifact files above exist for the run.
- **Current status:** **PASS** — last verified on 2026-04-08 with run id `20260408T113541Z` under `/tmp/prism_live_verify_1NzPum/20260408T113541Z/`.
- **Boundary / caveat:** fixture-driven mock execution proves artifact plumbing and infra snapshot creation, not authenticated exchange connectivity.

### 2) Isolation / schema / fail-closed decision bundle
- **Claim surface:** router isolation, schema rejection, redaction, offline reference pinning, connector guardrails, and PRISM decision fail-closed behavior are reproducibly enforced.
- **Command:**
  ```bash
  env -u KALSHI_PRIVATE_KEY_PATH \
      -u KALSHI_KEY_ID \
      -u KALSHI_KEY_SECRET \
      -u KALSHI_BEARER_TOKEN \
      -u KALSHI_TIMEOUT_S \
      python3 -m unittest -q \
      tests.test_live_kalshi_workflow \
      tests.test_live_mode_integration_mocked_connector \
      tests.test_kalshi_refs_and_isolation \
      tests.test_kalshi_live_connector \
      tests.test_prism_decision_interface
  ```
- **Expected evidence:**
  - `Ran 16 tests ... OK`
  - offline refs lockfile at `external/kalshi_org/KALSHI_REFS.lock`
  - mocked live-workflow artifacts emitted during the bundle run
- **Pass rule:** unittest exits `0`; the bundle reports `OK`; no Kalshi credentials are required.
- **Current status:** **PASS** — last verified on 2026-04-08 (`Ran 16 tests in 0.120s`, `OK`).
- **Boundary / caveat:** this proves the code surface and mock / offline safety rails. It does **not** by itself prove a real authenticated live probe occurred.

### 3) Authenticated production read-only proof
- **Claim surface:** the repo can perform a bounded authenticated production read-only verification and persist auditable artifacts without widening to a general write surface.
- **Command:**
  ```bash
  python3 scripts/kalshi/run_prod_read_only_verification.py
  ```
- **Expected evidence:**
  - `runs/<run_id>/kalshi_prod_read_only/prod_read_only_verification.json`
  - successful `balance`, `orders`, `positions`, `user_data_timestamp`, `markets`, and selected-market `orderbook` entries in the artifact
- **Pass rule:** command exits `0`; the JSON artifact records `ok: true` for the bounded authenticated read-only calls above.
- **Current status:** **PASS** — freshly rerun in this session with run id `kalshi-prod-readonly-20260425T030251Z`; artifact: `runs/kalshi-prod-readonly-20260425T030251Z/kalshi_prod_read_only/prod_read_only_verification.json`.
- **Boundary / caveat:** this is authenticated production **read-only** proof. It does not authorize live trading or prove the separate mock/live workflow harness ran end to end.

### 4) Research artifact integrity
- **Claim surface:** committed research result directories preserve `summary.json` hash integrity through their paired `artifact_hashes.json` files.
- **Command:**
  ```bash
  python3 - <<'PY'
  import hashlib, json, pathlib
  root = pathlib.Path('results')
  checked = 0
  mismatches = []
  missing = []
  for hashes in root.rglob('artifact_hashes.json'):
      d = hashes.parent
      summary = d / 'summary.json'
      if not summary.exists():
          missing.append(str(d))
          continue
      data = json.loads(hashes.read_text())
      want = data.get('summary.json')
      got = hashlib.sha256(summary.read_bytes()).hexdigest()
      checked += 1
      if want != got:
          mismatches.append(str(d))
  print({'checked': checked, 'missing_summary': len(missing), 'mismatches': len(mismatches)})
  PY
  ```
- **Expected evidence:** printed counts for checked result directories, missing summaries, and mismatches.
- **Pass rule:** `missing_summary == 0` and `mismatches == 0`.
- **Current status:** **PASS** — last verified on 2026-04-08 with `checked=353`, `missing_summary=0`, `mismatches=0`.
- **Boundary / caveat:** this is integrity proof for stored artifacts, not proof that the underlying experiments remain operationally rerunnable in the current runtime.

### 5) Safety-stop semantics
- **Claim surface:** the current reliability monitor semantics escalate to `SAFE_STOP` and suppress strategy output when threshold breaches demand it.
- **Command:**
  ```bash
  python3 scripts/phase20/run_phase20_reliability_demo.py
  ```
- **Expected evidence:**
  - `runs/phase20_reliability/safe_stop_decision.json`
  - `runs/phase20_reliability/safe_stop_monitor_results.json`
  - `runs/phase20_reliability/demo_summary.json`
  - `PHASE20_ALERT_EXAMPLES.md`
- **Pass rule:** the `safe_stop` fixture yields:
  - `global_action = SAFE_STOP`
  - `allow_strategy_output = false`
  - `manual_reset_required = true`
- **Current status:** **PASS** — last verified on 2026-04-08; the emitted summary shows `SAFE_STOP` with strategy output disabled.
- **Boundary / caveat:** this is fixture-backed monitor evidence. It is stronger than prose alone, but it is not the same as a full end-to-end trip of the live workflow's file-backed global kill switch.

### 6) Phase 19 state-hardening bundle
- **Claim surface:** the persistent-state path can resume, dedupe, reconcile, reject malformed sequences, and hold its invariants under tested single-host multiprocess contention.
- **Commands:**
  ```bash
  python3 scripts/phase19/run_phase19_state_reconcile.py --reset
  python3 scripts/phase19/run_phase19_validation_scenarios.py
  python3 scripts/phase19/run_phase19_adversarial_scenarios.py
  python3 scripts/phase19/run_phase19_multiprocess_contention.py
  ```
- **Expected evidence:**
  - `runs/phase19_state/reconciliation_report.json`
  - `runs/phase19_state/scenarios/*/scenario_result.json`
  - `runs/phase19_state/adversarial/summary.json`
  - `runs/phase19_state/contention/summary.json`
  - `Phase 19/PHASE19_RECONCILIATION_RESULTS.md`
  - `Phase 19/PHASE19_VALIDATION_EXPANDED_RESULTS.md`
  - `Phase 19/PHASE19_MULTIPROCESS_CONTENTION_RESULTS.md`
- **Pass rule:**
  - baseline reconcile reports `status = PASS` and `mismatch_count = 0`
  - validation scenario pack aggregate mismatch count is `0`
  - adversarial scenario pack reports `all_pass = true`
  - multiprocess contention summary reports `all_pass = true`
- **Current status:** **PASS** — freshly rerun on 2026-04-24. Current anchors:
  - baseline: `runs/phase19_state/reconciliation_report.json` → `status: PASS`, `mismatch_count: 0`
  - validation: `Phase 19/PHASE19_VALIDATION_EXPANDED_RESULTS.md`
  - adversarial: `runs/phase19_state/adversarial/summary.json` → `all_pass: true`, `total_mismatch_count: 0`
  - contention: `runs/phase19_state/contention/summary.json` and `Phase 19/PHASE19_MULTIPROCESS_CONTENTION_RESULTS.md` → `all_pass: true`
- **Boundary / caveat:** this is strong single-host state-hardening evidence for the tested scenarios. It is not proof of distributed-storage correctness across hosts.

### 7) Write-path authority narrowness audit
- **Claim surface:** only the explicitly allowed PRISM validation path may submit demo writes, and stray write-capable callsites are treated as blockers.
- **Command:**
  ```bash
  env -u KALSHI_PRIVATE_KEY_PATH \
      -u KALSHI_KEY_ID \
      -u KALSHI_KEY_SECRET \
      -u KALSHI_BEARER_TOKEN \
      python3 -m unittest -q tests.test_prism_execution_bypass_audit
  ```
- **Expected evidence:** unittest exits `0` and reports no unexpected write-capable call sites.
- **Pass rule:** no offenders are reported.
- **Current status:** **PASS** — freshly rerun on 2026-04-28 (`Ran 1 test in 0.933s`, `OK`). The prior offending script, `scripts/kalshi/run_demo_write_validation.py`, now routes to `scripts/run_prism_driven_demo_validation.py` instead of providing an independent write surface.
- **Boundary / caveat:** this audit is intentionally narrow. It proves repo-level write-path discipline against the current regex-defined surface; it does not grant broader execution authority.

### 8) DOG×PRISM mock-result ingestion
- **Claim surface:** DOG's PRISM contract mock result has been ingested into PRISM current truth without converting exploratory evidence into authorization.
- **Command:**
  ```bash
  python3 - <<'PY'
  import json, pathlib
  p = pathlib.Path('/repo/dog/Differential-Operator-Geometry/experiments/results/prism_contract_mock_metrics.json')
  data = json.loads(p.read_text())
  rest = data['methods']['rest']
  recip = data['methods']['reciprocal_only']
  score = data['scorecard']
  assert data['mode'] == 'paper_mock_only'
  assert score['decision'] == 'STOP_OR_REFINE'
  assert score['reciprocal_only_remains_enough'] is True
  assert recip['contract_classification_error'] == rest['contract_classification_error']
  assert recip['false_pass_rate'] == rest['false_pass_rate']
  assert recip['runtime_ms_mean'] < rest['runtime_ms_mean']
  assert recip['stability'] < rest['stability']
  print({
      'decision': score['decision'],
      'rest_contract_error': rest['contract_classification_error'],
      'reciprocal_contract_error': recip['contract_classification_error'],
      'rest_false_pass': rest['false_pass_rate'],
      'reciprocal_false_pass': recip['false_pass_rate'],
      'reciprocal_faster': recip['runtime_ms_mean'] < rest['runtime_ms_mean'],
      'reciprocal_more_stable': recip['stability'] < rest['stability'],
  })
  PY
  ```
- **Expected evidence:** printed dictionary showing `decision: STOP_OR_REFINE`, equal REST/reciprocal contract error and false-pass rates, and `reciprocal_faster: True`, `reciprocal_more_stable: True`.
- **Pass rule:** assertions pass; the PRISM status board, theorem-to-contract gate, and PRISM-side DOG×PRISM note all preserve paper/mock-only, non-authorizing language.
- **Current status:** **PASS** — verified on 2026-04-28 during PRISM ingestion of DOG's `prism_contract_mock_metrics.json`.
- **Boundary / caveat:** this is DOG-owned simulated evidence reviewed from PRISM. It does not validate REST, DOG, or PRISM for live use and does not satisfy the theorem-to-contract gate for a production interface. PRISM↔DOG collaboration is stood down as of `docs/project-plan/PRISM_DOG_STANDDOWN_NOTE_2026-04-30.md`.

### 9) Signal eligibility paper-mode contract
- **Claim surface:** the first theorem-to-contract row, signal eligibility, has a paper-mode artifact and fail-closed evaluator for posterior eligibility.
- **Command:**
  ```bash
  python3 -m unittest -q tests.test_signal_eligibility_contract
  ```
- **Expected evidence:** `Ran 8 tests ... OK`; tests cover contract non-authorization, valid eligibility, stale posterior, missing provenance, low confidence, contradictory evidence, invalid theorem assumption, and required negative-fixture enumeration.
- **Pass rule:** unittest exits `0`; `docs/project-plan/contracts/signal_eligibility_contract.json` remains paper-mode-only and non-authorizing.
- **Current status:** **PASS** — verified on 2026-04-30 (`Ran 8 tests in 0.001s`, `OK`).
- **Boundary / caveat:** this satisfies B1 in paper mode only. It does not authorize live use and does not complete the broader theorem-to-contract implementation; B4-B8 remain exploratory/missing/blocked after the current B2/B3 slices.

### 10) Theorem-assumption signal mapping
- **Claim surface:** promoted theorem assumptions for signal eligibility cannot remain prose-only; each has a mapped field, required pass value, fail-closed reason, and artifact location.
- **Command:**
  ```bash
  python3 -m unittest -q tests.test_theorem_assumption_mapping
  ```
- **Expected evidence:** `Ran 4 tests ... OK`; tests cover non-authorization, complete mapping, missing mapping failure, and bad field mapping failure.
- **Pass rule:** unittest exits `0`; `docs/project-plan/contracts/theorem_assumption_signal_mapping.json` maps exactly the evaluator's required theorem assumptions and remains paper-mode-only.
- **Current status:** **PASS** — verified on 2026-04-30 (`Ran 4 tests in 0.001s`, `OK`).
- **Boundary / caveat:** this satisfies B2 in paper mode only. It does not authorize live use and does not complete the broader theorem-to-contract implementation; B4-B8 remain exploratory/missing/blocked after the current B3 slice.

### 11) Execution gating paper-mode contract
- **Claim surface:** paper-mode execution candidates must pass decision-artifact linkage, explicit paper-only approval, default-off, no-trade skip, and no-live/write request gates before any paper execution can advance.
- **Command:**
  ```bash
  python3 -m unittest -q tests.test_execution_gating_contract
  ```
- **Expected evidence:** `Ran 9 tests ... OK`; tests cover contract non-authorization, valid paper trade request, missing `decision_artifact_id`, missing paper approval, default-off mode, no-trade skip, live-write request rejection, order-placement request rejection, and expired paper approval.
- **Pass rule:** unittest exits `0`; `docs/project-plan/contracts/execution_gating_contract.json` remains paper-mode-only and non-authorizing, and the evaluator does not import/call exchange clients.
- **Current status:** **PASS** — verified on 2026-05-02 (`Ran 9 tests in 0.001s`, `OK`).
- **Boundary / caveat:** this satisfies B3 in paper mode only. It does not authorize live use, does not add an execution runner, and does not complete the broader theorem-to-contract implementation; B4-B8 remain exploratory/missing/blocked.

### 12) Risk throttle paper-mode contract
- **Claim surface:** paper-mode candidates must pass conservative fixture-only risk throttles before any broader paper-mode bundle can treat a candidate as risk-allowed.
- **Command:**
  ```bash
  python3 -m unittest -q tests.test_risk_throttle_contract
  ```
- **Expected evidence:** `Ran 11 tests ... OK`; tests cover contract non-authorization, valid fixture candidate, max notional, max size, market count, concentration, drawdown, stale-data safe stop, confidence-to-position limit, manual reset requirement, and required negative-fixture enumeration.
- **Pass rule:** unittest exits `0`; `docs/project-plan/contracts/risk_throttle_contract.json` remains paper-mode-only and non-authorizing, and numeric defaults remain conservative fixture-only placeholders rather than live sizing policy.
- **Current status:** **PASS** — verified on 2026-05-02 (`Ran 11 tests in 0.001s`, `OK`).
- **Boundary / caveat:** this satisfies B4 in paper mode only and captures B5's numeric-default decision as conservative fixture-only placeholders. It does not authorize live sizing, live use, order placement, or broader implementation; B6-B8 remain exploratory/missing/blocked.

### 13) Monitoring invariant paper-mode contract
- **Claim surface:** paper-mode monitoring snapshots must distinguish heartbeat freshness, reconciliation, feed contradiction, alert thresholds, runtime degraded/blocked/unauthorized labels, and safe-stop/manual-reset disposition.
- **Command:**
  ```bash
  python3 -m unittest -q tests.test_monitoring_invariant_contract
  ```
- **Expected evidence:** `Ran 11 tests ... OK`; tests cover contract non-authorization, valid snapshot, stale heartbeat, reconciliation mismatch, feed contradiction alert, degraded runtime, blocked runtime, unauthorized runtime, alert threshold, safe-stop/manual-reset disposition, and required negative-fixture enumeration.
- **Pass rule:** unittest exits `0`; `docs/project-plan/contracts/monitoring_invariant_contract.json` remains paper-mode-only and non-authorizing, and the evaluator does not import/call exchange clients.
- **Current status:** **PASS** — verified on 2026-05-02 (`Ran 11 tests in 0.001s`, `OK`).
- **Boundary / caveat:** this satisfies B6 in paper mode only. It does not authorize live monitoring, live use, order placement, or broader implementation; B7-B8 remain exploratory/missing/blocked.

### 14) Artifact-requirement paper-mode contract
- **Claim surface:** paper-mode evidence must have deterministic, hash-checked posterior → decision → paper-execution lineage, immutable retention, and explicit status/demotion update metadata before it can enter a future contract bundle.
- **Command:**
  ```bash
  python3 -m unittest -q tests.test_artifact_requirement_contract
  ```
- **Expected evidence:** `Ran 10 tests ... OK`; tests cover a valid end-to-end chain plus nondeterministic IDs, hash mismatch, broken lineage, mutable retention, missing current-truth update, missing stale-claim demotion, and live-write rejection.
- **Pass rule:** unittest exits `0`; `docs/project-plan/contracts/artifact_requirement_contract.json` remains paper-mode-only and non-authorizing, and the evaluator imports no exchange client.
- **Current status:** **PASS** — verified on 2026-09-05 (`Ran 10 tests in 0.001s`, `OK`).
- **Boundary / caveat:** this satisfies B7 in paper mode only. It does not authorize live monitoring, live use, order placement, or broader implementation; B8 remains required.

### 15) Credential-free paper-mode contract bundle
- **Claim surface:** all B1–B7 paper-mode contracts can be evaluated together on one deterministic in-memory fixture while listed Kalshi credential variables are absent.
- **Command:**
  ```bash
  OUT="$(mktemp -d)"
  env -u KALSHI_PRIVATE_KEY_PATH \
      -u KALSHI_KEY_ID \
      -u KALSHI_KEY_SECRET \
      -u KALSHI_BEARER_TOKEN \
      python3 scripts/run_paper_mode_contract_bundle.py \
      --out "$OUT/paper_mode_contract_bundle.json"
  ```
- **Expected evidence:** a JSON artifact with `status: PASS`, six successful checks (signal eligibility, theorem mapping, execution gating, risk throttles, monitoring invariants, and artifact requirements), no credential variables present, and valid cross-contract lineage.
- **Pass rule:** command exits `0`; `docs/project-plan/contracts/paper_mode_contract_bundle.json` remains paper-mode-only and non-authorizing. The same command exits nonzero and writes a `BLOCKED` artifact if any listed credential variable is present.
- **Current status:** **PASS** — verified on 2026-09-05; the runner wrote a PASS artifact with all six checks successful.
- **Boundary / caveat:** this satisfies B8 only as fixture-based control integration. It does not create an execution runner, validate a model, start A2, authorize a venue call, or permit order placement.

## Persistence / restart / contention control surface
The dedicated Phase 19 checklist remains the place to keep this verification surface fresh:
- `scripts/phase19/run_phase19_state_reconcile.py --reset`
- `scripts/phase19/run_phase19_validation_scenarios.py`
- `scripts/phase19/run_phase19_adversarial_scenarios.py`
- `scripts/phase19/run_phase19_multiprocess_contention.py`

See [`PERSISTENCE_CONTENTION_CHECKLIST.md`](./PERSISTENCE_CONTENTION_CHECKLIST.md) for the exact artifact anchors and execution notes.

## Strongest current conclusion
The repo now has a compact current verification surface backed by command outputs for the formerly disputed areas: Phase 19 state-hardening, authenticated production read-only provenance, write-path authority narrowness, DOG×PRISM paper/mock result ingestion, the B1 signal eligibility paper-mode contract, the B2 theorem-assumption signal mapping, the B3 execution-gating paper-mode contract, the B4 risk-throttle paper-mode contract, the B6 monitoring-invariant paper-mode contract, the B7 artifact-requirement contract, and the B8 credential-free bundle. That materially improves honesty and reproducibility, but it still does **not** authorize live trading, validate current REST for PRISM live use, revive DOG collaboration, or replace the labelled-A1 evidence required before any alpha-rebuild progression.
