# REMEDIATION REPO CODE AUDIT MASTER (BLOCK A)

Scope: active code path verification for economics, validator/trigger, routing, state store, paper desk, correction, stress harness, final packet generator.

Safety: audit-only; no live trading performed.


## Path Existence Verification

- [x] `src/prism_director/live_kalshi/workflow.py` (economics) — StreamingPosteriorStore.update + paper edge routing
- [x] `src/prism_director/stage10/paper_desk.py` (economics) — run_phase10_paper_desk PnL replay/forward simulator
- [x] `src/prism_director/stage8/control_plane.py` (validator_trigger) — PretradeValidator.validate_row + TriggerEngine.apply
- [x] `src/prism_director/boundary/router.py` (routing) — DirectorRouter.validate_and_route + redact
- [x] `src/prism_director/workflows/registry.py` (routing) — _live_kalshi_router allowlist + workflow DAG
- [x] `src/prism_director/live_kalshi/state_store.py` (state_store) — PersistentStateStore upsert/snapshot
- [x] `src/prism_director/live_kalshi/kill_switch.py` (state_store) — GlobalKillSwitchService.is_tripped
- [x] `src/prism_director/live_kalshi/paper_order_router.py` (paper_desk) — PaperOrderRouter.maybe_route
- [x] `src/prism_director/stage10/paper_desk.py` (paper_desk) — Phase10 replay + forward paper simulation artifacts
- [x] `src/prism_director/stage11/workflow.py` (correction) — run_phase11_autonomous_correction
- [x] `src/prism_director/stage12/stress_fault.py` (stress_harness) — run_phase12_stress_fault fault matrix + autoblock proof
- [x] `src/prism_director/stage13/final_packet.py` (final_packet_generator) — run_phase13_final_packet manifest/registry/certificate

## Entrypoints and Test Anchors

| Component | Primary Entrypoint(s) | Validation Tests |
|---|---|---|
| economics | `scripts/run_live_kalshi_prism_test.py` | `tests/test_live_kalshi_workflow.py;tests/test_live_mode_integration_mocked_connector.py` |
| economics | `scripts/run_phase10_paper_desk.py` | `tests/test_stage12_phase13_packet.py (upstream artifact contract only)` |
| validator_trigger | `scripts/dryrun_phase8_control_plane.py` | `tests/test_stage8_control_plane.py;tests/test_stage12_phase13_packet.py` |
| routing | `src/prism_director/workflows/registry.py` | `tests/test_live_kalshi_workflow.py;tests/test_kalshi_refs_and_isolation.py` |
| routing | `src/prism_director/workflows/registry.py` | `tests/test_live_kalshi_workflow.py;tests/test_market_discovery_workflow.py` |
| state_store | `src/prism_director/live_kalshi/service_registry.py` | `tests/test_live_mode_integration_mocked_connector.py (indirect)` |
| state_store | `src/prism_director/live_kalshi/service_registry.py` | `tests/test_kalshi_refs_and_isolation.py (infra isolation), workflow tests (indirect)` |
| paper_desk | `src/prism_director/live_kalshi/workflow.py` | `tests/test_live_kalshi_workflow.py (indirect incidents)` |
| paper_desk | `scripts/run_phase10_paper_desk.py` | `tests/test_stage12_phase13_packet.py (artifact chain)` |
| correction | `scripts/run_phase11_autocorrection.py` | `tests/test_stage12_phase13_packet.py (consumes outputs)` |
| stress_harness | `scripts/run_phase12_stress_fault.py` | `tests/test_stage12_phase13_packet.py` |
| final_packet_generator | `scripts/run_phase13_final_packet.py` | `tests/test_stage12_phase13_packet.py` |

## Dependency & Risk Notes

### economics: `src/prism_director/live_kalshi/workflow.py`
- Dependencies: src.prism_kalshi_live.mapping.events_to_evidence,boundary.router,service_registry
- Risk: Mock/live mode divergence; implicit min_edge=0.03 hardcoded; depends on connector event quality
### economics: `src/prism_director/stage10/paper_desk.py`
- Dependencies: pandas,matplotlib(optional),csv/json filesystem
- Risk: Capital/risk model simplified; fallback from stage6 may change semantics; reconciliation failure hard-stops
### validator_trigger: `src/prism_director/stage8/control_plane.py`
- Dependencies: dataclasses,datetime,typing
- Risk: In-memory duplicate tracking resets per process; no persisted nonce ledger
### routing: `src/prism_director/boundary/router.py`
- Dependencies: boundary.schemas JSON schema validator
- Risk: Allow-list omissions can block valid flows; payload size cap 256KB may truncate large batches
### routing: `src/prism_director/workflows/registry.py`
- Dependencies: boundary.router Route/RouterConfig
- Risk: Misconfigured route table is single point of failure for cross-vertical traffic
### state_store: `src/prism_director/live_kalshi/state_store.py`
- Dependencies: json,Path,time
- Risk: Corrupt file fallback marks meta.corrupt but preserves operation; no lock/atomic write
### state_store: `src/prism_director/live_kalshi/kill_switch.py`
- Dependencies: json,Path,time
- Risk: Parse errors default to enabled=True (safe fail-closed) can halt runs unexpectedly
### paper_desk: `src/prism_director/live_kalshi/paper_order_router.py`
- Dependencies: json,time,pathlib
- Risk: JSONL append no fsync; duplicate intents possible across restarts
### paper_desk: `src/prism_director/stage10/paper_desk.py`
- Dependencies: pandas,matplotlib(optional)
- Risk: Assumes entry_price is tradable fill; no slippage model in fallback path
### correction: `src/prism_director/stage11/workflow.py`
- Dependencies: pandas,csv,json
- Risk: Threshold policy hardcoded defaults; may over-quarantine on low support
### stress_harness: `src/prism_director/stage12/stress_fault.py`
- Dependencies: stage8.control_plane,pandas(optional matplotlib)
- Risk: Covers deterministic synthetic cases only; does not model connector/network faults
### final_packet_generator: `src/prism_director/stage13/final_packet.py`
- Dependencies: hashlib,json,os
- Risk: Approval flag trusts stage12 json booleans; no signature/attestation verification

## Active Path Flow (high-level)

1. **Routing boundary** (`boundary/router.py`, `workflows/registry.py`) validates and enforces allowed cross-vertical messages.
2. **Economics stream** (`live_kalshi/workflow.py`) converts events to evidence, updates posterior, and emits paper intents via `paper_order_router.py`.
3. **State controls** (`kill_switch.py`, `state_store.py`) gate runtime safety and persistence.
4. **Paper desk economics** (`stage10/paper_desk.py`) replays/backtests and computes PnL/reconciliation artifacts.
5. **Correction policy** (`stage11/workflow.py`) classifies underperformance and routes remediation.
6. **Stress harness** (`stage12/stress_fault.py`) injects deterministic failures against `stage8/control_plane.py` validator/trigger logic.
7. **Final packet** (`stage13/final_packet.py`) composes approval-ready paper-only packet from stage12 (and optional stage10/11) artifacts.


## Gaps / Attention Items

- Stage8 duplicate detection is process-local (no durable nonce/order cache).
- Stage10 fallback economics from stage6 can diverge from stage7 backtest semantics.
- Stage12 does not cover network/connector chaos scenarios; only synthetic row faults.
- Stage13 approval-ready flag trusts prior artifact booleans (no cryptographic attestations).
