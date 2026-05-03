# PRISM Theorem-to-Contract Gate

_Last updated: 2026-05-02_

## Purpose
Before PRISM expands into a broader trading pipeline or DOG/PRISM cross-collaboration work, core PRISM theorem assumptions and guarantees must be translated into explicit operational contracts.

This gate is non-authorizing. Passing or drafting this document does **not** grant live-trading permission, does **not** widen write authority, and does **not** relax the current paper-only / explicit-approval boundary. The implementation-readiness ledger is tracked at `docs/project-plan/PAPER_MODE_CONTRACT_IMPLEMENTATION_READINESS_LEDGER_2026-04-28.md`; the owner-laned backlog/go-no-go checkpoint is tracked at `docs/project-plan/CONTRACT_GATE_BACKLOG_GO_NO_GO_2026-04-28.md`. PRISM↔DOG collaboration is stood down by `docs/project-plan/PRISM_DOG_STANDDOWN_NOTE_2026-04-30.md`.

## Gate rule
No broader trading-pipeline work may claim PRISM authority unless it maps each promoted model/theorem claim to all five contract classes below:
1. signal eligibility,
2. execution gating,
3. risk throttles,
4. monitoring invariants,
5. artifact requirements.

If any class is unmapped, the pipeline may run only as exploratory or paper-only infrastructure and must not inherit PRISM readiness language.

## Contract class requirements

### 1) Signal eligibility contract
Must define:
- required posterior artifact fields and schema version;
- minimum evidence provenance for using a posterior in a signal;
- calibration/freshness requirements;
- abstention conditions when posterior, market data, or provenance is missing;
- theorem assumptions that must hold before a signal is eligible.

Minimum output: `signal_eligibility_contract.json` or equivalent doc row with explicit pass/fail fields. Current paper-mode artifacts: `docs/project-plan/contracts/signal_eligibility_contract.json` and `docs/project-plan/contracts/theorem_assumption_signal_mapping.json`, with evaluators `src/prism_director/trading/signal_eligibility.py` / `src/prism_director/trading/theorem_assumption_mapping.py` and tests `tests/test_signal_eligibility_contract.py` / `tests/test_theorem_assumption_mapping.py`.

### 2) Execution gating contract
Must define:
- one sanctioned execution path;
- required `decision_artifact_id` linkage;
- approval-token and explicit authorization semantics;
- default-off behavior for live/write actions;
- negative tests proving missing gates fail closed.

Minimum output: command-backed verification row proving no alternate write-capable callsite bypasses the sanctioned path. Current paper-mode artifact: `docs/project-plan/contracts/execution_gating_contract.json`, with evaluator `src/prism_director/trading/execution_gating.py` and tests `tests/test_execution_gating_contract.py`.

### 3) Risk throttle contract
Must define:
- max notional / size / market-count limits;
- exposure concentration limits;
- drawdown, error-rate, and stale-data stop conditions;
- manual reset requirements after safe-stop;
- relationship between theorem confidence bounds and operational position limits.

Minimum output: machine-readable throttle config plus tests or run artifacts showing throttle enforcement. Current paper-mode artifact: `docs/project-plan/contracts/risk_throttle_contract.json`, with evaluator `src/prism_director/trading/risk_throttles.py` and tests `tests/test_risk_throttle_contract.py`. Numeric defaults are conservative fixture-only placeholders, not live sizing policy.

### 4) Monitoring invariant contract
Must define:
- required heartbeat/freshness metrics;
- state reconciliation checks;
- feed staleness and contradiction detection;
- alert thresholds and safe-stop transitions;
- what constitutes degraded vs blocked vs unauthorized operation.

Minimum output: monitoring run artifact or test showing invariant evaluation and failure disposition. Current paper-mode artifact: `docs/project-plan/contracts/monitoring_invariant_contract.json`, with evaluator `src/prism_director/trading/monitoring_invariants.py` and tests `tests/test_monitoring_invariant_contract.py`.

### 5) Artifact requirement contract
Must define:
- required run manifest fields;
- required posterior/decision/execution linkage artifacts;
- retention and hash/integrity expectations;
- current-truth update path back to `STATUS_BOARD.md` and `VERIFICATION_MATRIX.md`;
- rules for demoting stale claims.

Minimum output: artifact manifest schema and verification row tying command output to artifacts.

## DOG/PRISM cross-collaboration readiness rule
DOG/PRISM cross-collab can proceed only in one of two modes:
- **Exploratory mode:** no PRISM readiness inheritance, no live/write authority, paper-only outputs.
- **Contracted mode:** each DOG-facing signal/execution/risk/monitor/artifact interface satisfies the five contract classes above and is referenced from the active truth layer.

## Current status
`B1_B2_B3_B4_B6_SIGNAL_EXECUTION_RISK_MONITORING_GATES_SATISFIED / DOG_STOOD_DOWN / BROADER_IMPLEMENTATION_NOT_YET_SATISFIED`.

The gate is drafted, and the first approved DOG×PRISM paper/mock-only spike is closed in PRISM current truth as STOP_OR_REFINE via `docs/project-plan/DOG_PRISM_CONTRACT_MOCK_EVALUATION_NOTE_2026-04-28.md`. DOG's mock result did not justify promoting current REST: reciprocal-only matched REST on contract classification and false-pass risk while running faster and producing a more stable representation. PRISM↔DOG collaboration is now stood down unless explicitly reauthorized. B1 signal eligibility, B2 theorem-assumption mapping, B3 execution gating, B4 risk throttles, and B6 monitoring invariants are satisfied in paper mode via `docs/project-plan/contracts/signal_eligibility_contract.json`, `docs/project-plan/contracts/theorem_assumption_signal_mapping.json`, `docs/project-plan/contracts/execution_gating_contract.json`, `docs/project-plan/contracts/risk_throttle_contract.json`, and `docs/project-plan/contracts/monitoring_invariant_contract.json`, but the broader implementation remains NO-GO: B7-B8 have not all mapped and verified concrete interfaces through the remaining contract classes. Until that mapping exists and is verified, broader work remains exploratory/paper-only and non-authorizing.
