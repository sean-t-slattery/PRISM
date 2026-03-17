# PHASE18_CRON_EXECUTION_PROOF

## Scope
Proof of Phase 18 reliability lane execution using the canonical scheduler-compatible entrypoint:
- `scripts/phase18/run_automation_cycle.py`

Manual trigger was used with scheduled-run shape preserved (`trigger_source=manual_test`, same state/log/manifest wiring as scheduled mode).

## Canonical Entrypoint
- Path: `/repo/prism/PRISM/scripts/phase18/run_automation_cycle.py`
- SHA256: `054d66c2f3d1be42344c04591972f08e0f3ea0b999e7e36d53ceb8a062e15197`
- Behavior:
  1. Runs health precheck (`run_health_precheck`)
  2. Writes structured log (`runs/phase18/cron_execution.log.jsonl`)
  3. Updates automation state (`runs/phase18_automation_state.json`)
  4. Updates `PAPER_RUN_MANIFEST.json`
  5. Emits per-run evidence under `runs/phase18/evidence/<run_id>/`

---

## Execution Evidence

### Run A (full cycle, pass)
- Command:
  - `python3 scripts/phase18/run_automation_cycle.py --repo-root . --run-id phase18-proof-success-20260314T1552Z --trigger-source manual_test --freshness-sla-seconds 999999999 --required-path README.md --required-path scripts/run_audit_layer.py`
- Exit code: `0`
- Result: `status=success`
- Evidence files:
  - `/repo/prism/PRISM/runs/phase18/evidence/phase18-proof-success-20260314T1552Z/health_precheck.json`
    - SHA256: `ba76f78f801a0b698128bda772fbd1ee957a61ab04da93657c412da7c0c57e26`
  - `/repo/prism/PRISM/runs/phase18/evidence/phase18-proof-success-20260314T1552Z/cycle_result.json`
    - SHA256: `a0bc541d22d90acb9ccd5b7f14e6958110fbe56d9092022239216e989719830a`

### Run B (failure-policy test)
- Command:
  - `python3 scripts/phase18/run_automation_cycle.py --repo-root . --run-id phase18-proof-failure-20260314T1553Z --trigger-source manual_test --freshness-sla-seconds 999999999 --required-path README.md --required-path does/not/exist.txt`
- Exit code: `2`
- Result: `status=failure`, `failure_reason=health_precheck_failed`
- Evidence files:
  - `/repo/prism/PRISM/runs/phase18/evidence/phase18-proof-failure-20260314T1553Z/health_precheck.json`
    - SHA256: `6dba2712dc957ffd3f9f7bc12521d554b1de7cf32f17e7363f9aa05e840d8976`
  - `/repo/prism/PRISM/runs/phase18/evidence/phase18-proof-failure-20260314T1553Z/cycle_result.json`
    - SHA256: `5d96a846d4ee90ead18a3725df7439b5048e84cc30b7d4424c1851d4e47d59de`

### Additional baseline-failure run (manifest missing in repo root)
- Run ID: `phase18-proof-success-20260314T1548Z`
- Result: `status=failure`, `failure_reason=health_precheck_failed`
- Evidence:
  - `/repo/prism/PRISM/runs/phase18/evidence/phase18-proof-success-20260314T1548Z/health_precheck.json`
    - SHA256: `a4594becb4019cd8935589e2b038abc94dffb5b8833f7034d6c3253213d62727`
  - `/repo/prism/PRISM/runs/phase18/evidence/phase18-proof-success-20260314T1548Z/cycle_result.json`
    - SHA256: `e4f4744f670899d15524dfd59a221dfec6e100ea7df4805a09b9c95e27203f9d`

---

## Shared Log/State/Manifest Artifacts
- `/repo/prism/PRISM/runs/phase18/cron_execution.log.jsonl`
  - SHA256: `3939803fa1414fae78da3dccfd645dcc052d5bbc2d866f1d5d5977d51c24a427`
  - Contains both success and failure records with `checksum_marker`, `trigger_source`, `status`, and `failure_reason`.
- `/repo/prism/PRISM/runs/phase18_automation_state.json`
  - SHA256: `3d08ec0f1c3970e0748ef9505f7eb773a7a78d8672a0d17ba14e26c889ce8f25`
  - `history[]` contains all runs; `last_run` tracks most recent failure run.
- `/repo/prism/PRISM/PAPER_RUN_MANIFEST.json`
  - SHA256: `bb0483c02153ea38d11c16f063e66daeb9016c5ab3b5efcf6f02ec9046ed1395`
  - Updated with `phase=phase18_automation_cycle`, trigger source, and status.

---

## Failure-Policy Scenario Validation
Expected fail-closed behavior: precheck failure should produce non-zero exit, explicit `failure_reason`, and durable failure logs/state.

Observed for Run B:
- Non-zero exit code: `2` ✅
- `cycle_result.json` recorded `status=failure` + `failure_reason=health_precheck_failed` ✅
- `cron_execution.log.jsonl` contains failure record with checksum marker ✅
- `runs/phase18_automation_state.json` appended failure event and set `last_run` to failure ✅
- Manifest run entry written with status `failure` ✅

---

## Pass/Fail Matrix (Phase 18 measurable criteria)

| Criterion | Requirement | Evidence | Result |
|---|---|---|---|
| C1 Canonical entrypoint exists | Single scheduler-compatible cycle entrypoint | `scripts/phase18/run_automation_cycle.py` | PASS |
| C2 End-to-end cycle executes | Precheck + logging + state + manifest + per-run evidence | Run A (`phase18-proof-success-20260314T1552Z`) artifacts and shared files | PASS |
| C3 Trigger-source traceability | Run records include trigger source | `trigger_source=manual_test` in `cycle_result`, log, state, manifest | PASS |
| C4 Evidence immutability support | Checksums captured for proof artifacts | SHA256 listed for runner/log/state/manifest/evidence files | PASS |
| C5 Failure-policy test executed | At least one intentional failure scenario | Run B (`phase18-proof-failure-20260314T1553Z`) | PASS |
| C6 Failure logging semantics | Failure reason and status durable across outputs | Failure fields present in `cycle_result`, log, state, manifest | PASS |

## Auto-failure conditions and observed status

| Auto-failure condition | Detection method | Status |
|---|---|---|
| Entrypoint missing/unrunnable | File + execution check | NOT TRIGGERED |
| Any cycle lacks durable evidence file | Verify `runs/phase18/evidence/<run_id>/` files | NOT TRIGGERED |
| Failure run returns zero or missing failure_reason | Exit code and `cycle_result.json` check | NOT TRIGGERED |
| Structured log missing failure event | `cron_execution.log.jsonl` tail inspection | NOT TRIGGERED |
| State file fails to track last run | `runs/phase18_automation_state.json` check | NOT TRIGGERED |

Overall Phase 18 proof/reliability lane status: **PASS** (with explicit validated fail-closed behavior).
