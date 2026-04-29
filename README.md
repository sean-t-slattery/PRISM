# PRISM

## Abstract
PRISM (Probabilistic Regime-Integrated Signal Model) is a research and operations framework for Bayesian market inference under strict governance controls. The repository combines:
- theory-aligned model code,
- synthetic experiment programs,
- real-data adapter workflows, and
- paper-only operational gates.

PRISM is designed for reproducibility and conservative interpretation. Results in this repository should not be interpreted as live-trading authorization.

---

## Introduction
PRISM evolved from CAPOPM and is organized to separate **model validity**, **operational reliability**, and **approval semantics**.

The system is intentionally fail-closed:
- it prefers explicit evidence over implied readiness,
- it preserves paper-only boundaries unless explicitly changed by user authority,
- and it prevents overclaiming from partial evidence.

---

## Methods

### 1) Theoretical model core
The canonical Bayesian core is implemented under `src/capopm/`.

Core modules include:
- structural and hybrid priors,
- likelihood and posterior updates,
- pricing/projection utilities,
- market simulation and correction layers.

### 2) Synthetic validation program
Synthetic validation is executed through tiered experiments (A/B/C families), with standardized outputs under `results/` and per-scenario audit artifacts.

Primary entry points:
- `run_paper_suite.py`
- `scripts/run_audit_layer.py`

### 3) Real-data evidence adapter
PRISM includes a real-data pathway that converts market microstructure data into evidence tape compatible with the Bayesian inference seam. This layer is intended for controlled evaluation and comparison, not for unrestricted deployment claims.

Key paths:
- `src/capopm/realdata/`
- `scripts/run_databento_live_probe.py`
- `scripts/run_experiment.py`

### 4) Governance and no-overclaim controls
Policy and gate enforcement are first-class components. Important mechanisms include:
- artifact and manifest tracking,
- explicit phase-level governance specs,
- preapproval gating semantics,
- signoff interpretation controls.

Relevant files:
- `Governance/`
- `PAPER_RUN_MANIFEST.json`
- `Phase 18/` through `Phase 28/`

### 5) Reproducibility and execution discipline
Most workflows are script-driven and write auditable artifacts to repo-visible paths. Rebuild-oriented workflow:

```bash
python3 scripts/reproduce_prism_results.py
```

---

## Project Layout (Core)

```text
src/capopm/                    Bayesian core + experiments
scripts/                       Reproducible runners and checks
results/                       Scenario-level outputs and audits
runs/                          Program and operational evidence bundles
Governance/                    Phase governance contracts
Phase 18 ... Phase 28/         Operational governance and readiness artifacts
docs/                          Technical and operational documentation
```

---

## How to Run (Common)

### Synthetic paper suite
```bash
python3 run_paper_suite.py --tier paper
```

### Real-data probe (controlled)
```bash
PRISM_DATABENTO_LIVE=1 python3 scripts/run_databento_live_probe.py
```

### Real-data experiment campaign
```bash
PRISM_DATABENTO_LIVE=1 python3 scripts/run_experiment.py --scenario REALDATA_GRID_RUN
```

### Expanded real-data validation
```bash
PRISM_DATABENTO_LIVE=1 python3 scripts/run_experiment.py --scenario REALDATA_EXPANDED_VALIDATION_RUN
```

---

## Results (Theoretical / Synthetic / Live DataBento)

### Theoretical
- PRISM implements the CAPOPM-aligned Bayesian framework and associated correction/evaluation layers.
- Theoretical implementation completeness does not itself establish empirical validation.

### Synthetic
- Synthetic experiments and audits are implemented and reproducible.
- Current status should be treated conservatively: synthetic evidence is informative but not a blanket proof of live readiness.

### Live DataBento
- Live-data workflows exist for bounded, controlled evidence collection and evaluation.
- These results are **proxy/operational evidence**, not stand-alone proof of theoretical dominance or production authorization.

---

## Claim Discipline
- No single packet, run, or dashboard state should be interpreted as live-trading permission.
- Emulation-equivalent evidence is not wall-clock uptime evidence.
- Approval-packet completion is distinct from live authorization.
- Current status / blockers / next tasks are tracked in [`docs/project-plan/STATUS_BOARD.md`](docs/project-plan/STATUS_BOARD.md).
- Exact command-to-artifact verification rows are tracked in [`docs/project-plan/VERIFICATION_MATRIX.md`](docs/project-plan/VERIFICATION_MATRIX.md).
- Historical blocker packets demoted from current truth are indexed in [`docs/project-plan/HISTORICAL_PACKET_SUPERSESSION_2026-04-28.md`](docs/project-plan/HISTORICAL_PACKET_SUPERSESSION_2026-04-28.md).
- Broader trading-pipeline / DOG-facing PRISM authority claims must satisfy [`docs/project-plan/THEOREM_TO_CONTRACT_GATE.md`](docs/project-plan/THEOREM_TO_CONTRACT_GATE.md) first.
- As of the 2026-04-24 truth-hardening slice, the active current-truth layer records fresh PASS results for the full Phase 19 state-hardening bundle, a freshly rerun authenticated production read-only proof, and a passing write-path authority audit. Those are verification claims, not authorization claims.


# PRISM-KALSHI

## Abstract
PRISM-KALSHI is the exchange-facing workflow layer for ingesting Kalshi market data, normalizing it into PRISM-compatible structures, and running controlled paper-mode workflows with strict governance boundaries.

## Introduction
PRISM-KALSHI is designed to:
- keep connector logic modular,
- preserve separation between data ingestion and model claims,
- and support paper-mode validation without exposing operational secrets.

It is implemented with mock-first testing and explicit boundaries around live actions.

## Project Layout

Key paths:
- `src/prism_kalshi_live/` — connectors, schemas, mapping, fixtures
- `src/prism_director/live_kalshi/` — workflow, paper order routing, state store, kill switch
- `scripts/run_kalshi_market_discovery.py` — discovery utility
- `scripts/run_live_kalshi_prism_test.py` — controlled workflow runner
- `docs/LIVE_KALSHI_WORKFLOW.md` and `docs/kalshi/` — runbooks/checklists

## Kalshi Workflow
1. **Discovery & intake**
   - Load market/event metadata through approved interfaces.
2. **Normalization**
   - Validate incoming structures against schema contracts.
3. **Event-to-evidence mapping**
   - Convert exchange events into PRISM-compatible evidence records.
4. **Paper-mode execution path**
   - Route through paper order logic and persistent state tracking.
5. **Monitoring and controls**
   - Apply kill-switch, lifecycle, and governance checks.
6. **Artifact emission**
   - Write auditable outputs to `runs/` and phase-governed packet locations.

No credentials, secrets, or account-sensitive details are documented in this README.

## Practical Commands

### Market discovery
```bash
python3 scripts/run_kalshi_market_discovery.py
```

### Controlled Kalshi workflow test
```bash
python3 scripts/run_live_kalshi_prism_test.py --mock
```

## Governance Boundary
- PRISM-KALSHI outputs can support readiness evaluation but do not grant live authorization on their own.
- Explicit user approval remains required for any live-pilot activation step.

## Remaining Work
- Expand run-backed evidence depth across longer organic operation windows.
- Preserve fresh state-hardening evidence whenever the persistence path changes instead of relying on stale PASS language.
- Continue collapsing residual historical packet sprawl so current truth stays concentrated in the board/matrix.
- Before any broader trading-pipeline expansion, translate core PRISM theorem assumptions and guarantees into explicit pipeline contracts for signal eligibility, execution gating, risk throttles, monitoring invariants, and artifact requirements.
- Maintain strict separation between paper-readiness evidence and live authorization semantics.
