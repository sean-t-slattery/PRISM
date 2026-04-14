# PRISM / PRISM-KALSHI Verification Matrix

_Last updated: 2026-04-14 (status-hardening slice: stale-status cleanup / dated verification provenance)_

This file maps current readiness-relevant claims to exact commands, expected artifacts, pass criteria, and honest current status.
It is a verification index, **not** a live-authorization packet.

## Conventions
- Commands assume repo root (`/repo/prism/PRISM`).
- In this runtime, `python3 -m unittest` is the portable test entrypoint; `pytest` is not installed.
- Status values:
  - **PASS** — the command has a dated successful verification note in this file and met the stated pass rule when last run.
  - **DEFINED** — command and artifact expectations are captured, but no dated successful verification run is recorded here yet.
  - **ENV-GATED** — command is defined, but the required credentials / inputs were not available for an honest run in the last verification attempt recorded here.
  - **BLOCKED** — the verification command has a dated failing verification note in this file and identifies a real blocker.
- This 2026-04-14 slice is a documentation-freshness cleanup only. It does **not** claim that the verification commands below were freshly rerun today unless a row says so explicitly.

## Current verification summary

| Verification area | Status | What is currently proven |
|---|---|---|
| Mocked workflow artifact emission | **PASS** | The mock CLI writes the expected `live_kalshi` artifacts and infra snapshot without network access. |
| Isolation / schema / fail-closed decision bundle | **PASS** | Router policy, schema rejection, redaction, offline Kalshi refs bootstrap, connector guardrails, and PRISM decision fail-closed behavior pass in one reproducible unittest bundle. |
| Authenticated read-only live probe | **ENV-GATED** | The exact command and artifact expectations are defined, but no authenticated live probe is recorded because the last verification attempt noted here did not have credentials or market ids. |
| Research artifact integrity | **PASS** | Recursive `artifact_hashes.json` checks matched `summary.json` for 353 result directories in the last recorded verification run. |
| Safety-stop semantics | **PASS** | The fixture-backed reliability monitor demo emitted a `SAFE_STOP` decision that disables strategy output and requires manual reset in the last recorded verification run. |
| Phase 19 persistence / contention harness surface | **BLOCKED** | The baseline state-reconcile harness last rerun on 2026-04-08 failed reconciliation on `reported.unrealized_pnl` drift (`expected 0.7`, `actual 0.35`); the validation-scenario, adversarial-scenario, and multiprocess-contention commands are surfaced separately as checklist-defined and still lack fresh recorded runs here. |
| Write-path authority narrowness audit | **BLOCKED** | The current audit flags `scripts/kalshi/run_demo_write_validation.py` as an unexpected `create_order` call site. |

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
- **Boundary / caveat:** this proves the code surface and mock / offline safety rails. It does **not** by itself prove a real authenticated live read-only probe occurred.

### 3) Authenticated read-only live probe
- **Claim surface:** the repo defines a bounded, opt-in, read-only live probe path that should emit the same artifact family as mock mode.
- **Command:**
  ```bash
  export KALSHI_BASE_URL="https://trading-api.kalshi.com"
  export KALSHI_KEY_ID="..."
  export KALSHI_KEY_SECRET="..."
  export KALSHI_TIMEOUT_S="10"
  python3 scripts/run_live_kalshi_prism_test.py \
    --live \
    --markets <MARKET_ID_1>,<MARKET_ID_2> \
    --max-runtime-s 60
  ```
- **Expected evidence:**
  - `runs/<run_id>/live_kalshi/summary.json`
  - `runs/<run_id>/live_kalshi/metrics_aggregated.csv`
  - `runs/<run_id>/live_kalshi/incidents.jsonl`
  - `runs/<run_id>/live_kalshi/markets/<market_id>/posterior_timeseries.csv`
- **Pass rule:** command exits `0`, emits artifacts, and performs only the documented read-only market discovery / market-data path.
- **Current status:** **ENV-GATED** — not executed in the last verification attempt recorded here because no opt-in credentials and concrete market ids were supplied.
- **Boundary / caveat:** until this row is backed by a fresh authenticated run artifact, the strongest honest claim is that the live read-only path is documented and code-surfaced, not currently evidenced in this runtime.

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

### 6) Baseline state reconcile demo
- **Claim surface:** the Phase 19 persistent-state path can resume, dedupe, and reconcile its stored state without surfacing a ledger/report mismatch.
- **Command:**
  ```bash
  python3 scripts/phase19/run_phase19_state_reconcile.py
  ```
- **Expected evidence:** artifact output under `runs/phase19_state/` plus a reconciliation summary with `status = PASS` and `mismatch_count = 0`.
- **Pass rule:** command exits `0`, writes the expected state artifacts, and the printed `reconciliation` block shows no mismatches.
- **Current status:** **BLOCKED** — last verified on 2026-04-08. The harness emitted state under `runs/phase19_state/`, but the reconciliation summary reported `status = FAIL`, `mismatch_count = 1`, and a concrete drift on `reported.unrealized_pnl` (`expected 0.7`, `actual 0.35`).
- **Boundary / caveat:** this is a useful control-surface result even though the command completed. The blocker is not “the script crashed”; it is that the current persisted-state demo does not reconcile cleanly enough to promote stronger restart/persistence claims.
- **Adjacent checklist rows now explicitly surfaced:**
  - `python3 scripts/phase19/run_phase19_validation_scenarios.py` — **DEFINED**, not freshly rerun in the verification history recorded here.
  - `python3 scripts/phase19/run_phase19_adversarial_scenarios.py` — **DEFINED**, not freshly rerun in the verification history recorded here.
  - `python3 scripts/phase19/run_phase19_multiprocess_contention.py` — **DEFINED**, not freshly rerun in the verification history recorded here.

### 7) Write-path authority narrowness audit
- **Claim surface:** only the explicitly allowed PRISM validation path may call `create_order`, and stray write-capable callsites are treated as blockers.
- **Command:**
  ```bash
  env -u KALSHI_PRIVATE_KEY_PATH \
      -u KALSHI_KEY_ID \
      -u KALSHI_KEY_SECRET \
      -u KALSHI_BEARER_TOKEN \
      python3 -m unittest -q tests.test_prism_execution_bypass_audit
  ```
- **Expected evidence:** unittest exits `0` and reports no unexpected `create_order` call sites.
- **Pass rule:** no offenders are reported.
- **Current status:** **BLOCKED** — the audit currently fails because it flags `scripts/kalshi/run_demo_write_validation.py` as an unexpected `create_order` call site.
- **Boundary / caveat:** this is exactly why the matrix exists: a repo can be broadly disciplined and still have a concrete launch-surface blocker that must be resolved or explicitly re-scoped.

## Persistence / restart / contention control surface
The repo now has a dedicated checklist for the Phase 19 state-hardening harnesses:
- `scripts/phase19/run_phase19_state_reconcile.py`
- `scripts/phase19/run_phase19_validation_scenarios.py`
- `scripts/phase19/run_phase19_adversarial_scenarios.py`
- `scripts/phase19/run_phase19_multiprocess_contention.py`

See [`PERSISTENCE_CONTENTION_CHECKLIST.md`](./PERSISTENCE_CONTENTION_CHECKLIST.md) for the exact command-to-artifact expectations before promoting fresh results into this matrix.

## Strongest current conclusion
The repo now has a single file that maps several important readiness-adjacent claims to exact commands and pass criteria. The verification surface is materially stronger than before the 2026-04-08 verification run this file records, but it still does **not** justify stronger claims than the evidence supports: authenticated read-only live proof remains env-gated, the baseline Phase 19 state reconcile harness exposes a concrete persistence mismatch that must be fixed before stronger restart claims, additional contention harnesses still need fresh artifact-backed runs, and the write-path authority audit currently exposes a real blocker.
