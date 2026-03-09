# WORKFLOW_DAG.md

PRISM Research System — Workflow DAG
Last Updated: 2026-03-07

---

# 1. Purpose

WORKFLOW_DAG.md defines the official workflow graph for the PRISM research system.

This file exists to ensure:

- the director always knows what comes next
- agents know their dependencies
- outputs are produced in the correct order
- long-running research can resume without confusion

This file is the source of truth for workflow order and stage dependencies.

---

# 2. Core Rule

All workflows in PRISM are controlled by:

- **prism-director**

No agent may independently advance the global system to a new stage.

Only prism-director may:

- start a stage
- mark a stage complete
- unlock downstream stages
- reroute around failures
- terminate or restart workflows

---

# 3. Global DAG Overview

PRISM has two main branches:

1. Research / Validation DAG
2. Market / Trading DAG

They remain partially separate until real-market validation begins.

```
prism-director
|
-----------------------------------------
|                                       |
Research / Validation DAG                Market / Trading DAG
|                                       |
synthetic validation                     live market monitoring
 theory-linked experiments               posterior-to-signal research
|                                       |
--------------- merge later ------------
|
real-market validation
|
trading strategy research
```

---

# 4. Research / Validation DAG

## Stage R0 — Governance / Canonical State

**Owner:** prism-director

**Supporting agents:** audit-agent, paper-agent

### Purpose

Establish the canonical rules before any experiment runs.

### Inputs

- MEMORY.md
- MEMORY_ARCHITECTURE.md
- SYSTEM_STATE.md
- AGENT_REGISTRY.md
- paper / theory files
- audit contracts

### Required outputs

- confirmed canonical scope
- frozen experiment definitions
- confirmed tier dependencies

### Completion rule

R0 is complete only when the director confirms that theory, audit standards, and experiment definitions are aligned.

### Unlocks

- R1

---

## Stage R1 — Core Model Implementation

**Owner:** modeling-agent

**Controlled by:** prism-director

### Purpose

Maintain the executable implementation of PRISM/CAPOPM Phases 1–7.

### Inputs

- canonical paper
- theory appendix
- implementation contracts

### Required outputs

- functioning prior code
- likelihood code
- posterior code
- correction layers
- metrics code

### Completion rule

Implementation must be stable enough for synthetic experiments.

### Unlocks

- R2

---

## Stage R2 — Synthetic Market Generation

**Owner:** simulation-agent

**Controlled by:** prism-director

### Purpose

Generate synthetic markets for theory-linked validation.

### Inputs

- experiment configs
- trader-type assumptions
- structural prior settings
- attack / distortion settings

### Required outputs

- synthetic transaction streams
- market trajectories
- ground-truth probabilities
- scenario metadata

### Completion rule

Synthetic data must exist for all required experiment scenarios.

### Unlocks

- R3

---

## Stage R3 — Experiment Execution

**Owner:** experiment-agent

**Controlled by:** prism-director

### Purpose

Run synthetic experiments across defined tiers and sweeps.

### Inputs

- synthetic data
- experiment configs
- deterministic seeds
- model baselines

### Required outputs

- metrics_aggregated.csv
- tests.csv
- summary.json
- reliability_<model>.csv

### Completion rule

All required scenarios for the stage must run successfully and write standard artifacts.

### Unlocks

- R4

---

## Stage R4 — Audit Validation

**Owner:** audit-agent

**Controlled by:** prism-director

### Purpose

Determine whether experiment outputs are claim-bearing.

### Inputs

- experiment artifacts
- audit rules
- calibration gates
- reproducibility requirements

### Required outputs

- audit.json
- pass/fail interpretation
- flagged limitations
- reproducibility status

### Completion rule

Audit must explicitly classify results as either:

- passed
- failed
- smoke-level / not yet validated

### Unlocks

- R5 only if results are sufficiently valid for reporting
- otherwise loops back to R2 or R3

---

## Stage R5 — Paper / Reporting Artifacts

**Owner:** paper-agent

**Controlled by:** prism-director

### Purpose

Convert audited experiment results into academic artifacts.

### Inputs

- audit-approved results
- figures / tables
- summary outputs

### Required outputs

- paper-ready tables
- figures
- textual summaries
- results sections consistent with audit findings

### Completion rule

No claim may exceed what audit supports.

### Unlocks

- R6

---

## Stage R6 — Tier Completion Review

**Owner:** prism-director

**Supporting agents:** audit-agent, paper-agent

### Purpose

Determine whether a full tier is complete.

### Inputs

- results from R5
- experiment dependency map
- tier rules

### Required outputs

- tier status update
- updated SYSTEM_STATE.md
- go / no-go decision for next tier

### Completion rule

Tier is complete only when all required experiments in that tier meet the necessary standard.

### Unlocks

- next research tier
- or market-side integration if synthetic prerequisites are met

---

# 5. Research Tier Sub-DAG

## Tier A — Mechanism Validation

**Order:**

- A1 INFO_EFFICIENCY_CURVES
- A2 TIME_TO_CONVERGE
- A3 STRATEGIC_TIMING_ATTACK

### Tier A dependency rule

Tier A must be completed before Tier B claims may be treated as empirically supported.

### Tier A outputs

- mechanism-level sanity checks
- learning behavior evidence
- robustness-to-timing evidence

### Tier A unlocks

- Tier B

---

## Tier B — Theoretical Consequence Validation

**Order:**

- B1 CORRECTION_NO_REGRET
- B2 ASYMPTOTIC_RATE_CHECK
- B3 MISSPECIFICATION_REGRET_GRID
- B4 REGIME_POSTERIOR_CONCENTRATION
- B5 ARBITRAGE_PROJECTION_IMPACT

### Tier B dependency rule

Tier B depends on Tier A passing.

### Tier B outputs

- empirical support for theorem-linked consequences
- regret results
- concentration results
- asymptotic behavior evidence

### Tier B unlocks

- Tier C

---

## Tier C — Stress / Falsification

Order can vary, but recommended sequence is:

- C1 ZERO_INFORMATION_MARKET
- C2 ADVERSARY_MAJORITARIAN
- C3 NONSTATIONARY_PTRUE_DRIFT
- C4 REGIME_SWITCH_MIDWINDOW
- C5 LIQUIDITY_DROPOUT
- C6 EXTREME_PRIOR_MISLEAD

### Tier C purpose

Document where PRISM fails and how it degrades.

### Tier C unlocks

- Tier D

---

## Tier D — Reproducibility / Publication Artifacts

Recommended order:

- D1 SCENARIO_REGISTRY_INDEX
- D2 FIGURE_FACTORY
- D3 TABLE_FACTORY
- D4 REPRO_CHECKPOINTS
- D5 FAILURE_ATLAS_REPORT

### Tier D purpose

Make the system externally reproducible.

### Tier D unlocks

- publication-grade synthetic validation status

---

# 6. Market / Trading DAG

## Stage M0 — External Integration Readiness

**Owner:** prism-director

**Supporting agents:** data-agent, market-agent, notification-agent

### Purpose

Verify external integrations before market workflows begin.

### Inputs

- Kalshi connection
- Databento connection
- email channel
- gateway container status

### Required outputs

- integration status summary
- known limitations
- confirmed service availability

### Current known state

- Kalshi discovery working
- contract retrieval working
- order placement disabled because account is unfunded
- Databento connected but not active in synthetic phase
- email active

### Unlocks

- M1

---

## Stage M1 — Market Data Ingestion

**Owner:** data-agent

**Controlled by:** prism-director

### Purpose

Collect and normalize external market data.

### Inputs

- exchange feeds
- prediction market data
- raw market metadata

### Required outputs

- normalized datasets
- schema-checked data
- ingestion logs

### Completion rule

Data must be analysis-ready.

### Unlocks

- M2

---

## Stage M2 — Market Monitoring

**Owner:** market-agent

**Controlled by:** prism-director

### Purpose

Monitor live contract states and market conditions.

### Inputs

- normalized market data
- active contract universe

### Required outputs

- contract snapshots
- liquidity snapshots
- volume snapshots
- price histories

### Completion rule

Market observations must be stable enough for posterior comparison.

### Unlocks

- M3

---

## Stage M3 — Posterior Extraction / Comparison

**Owner:** signal-agent

**Controlled by:** prism-director

### Purpose

Compare PRISM posterior probabilities against market-implied probabilities.

### Inputs

- market snapshots
- PRISM posterior outputs
- event definitions

### Required outputs

- posterior vs market comparison tables
- spread measures
- mispricing indicators
- candidate signal list

### Completion rule

Signal generation must be reproducible and tied to explicit market states.

### Unlocks

- M4

---

## Stage M4 — Trading Strategy Construction

**Owner:** strategy-agent

**Controlled by:** prism-director

### Purpose

Turn posterior discrepancies into tradeable rules.

### Inputs

- signal tables
- market constraints
- risk assumptions
- execution assumptions

### Required outputs

- strategy definitions
- entry / exit logic
- sizing logic
- risk controls

### Completion rule

Strategy must be explicit enough to backtest.

### Unlocks

- M5

---

## Stage M5 — Backtesting

**Owner:** strategy-agent

**Supporting agents:** data-agent, signal-agent

**Controlled by:** prism-director

### Purpose

Evaluate whether PRISM-derived signals produce economic value.

### Inputs

- historical signals
- market prices
- strategy rules

### Required outputs

- return summaries
- drawdown statistics
- hit rates
n- risk-adjusted performance
- limitations and caveats

### Completion rule

Backtests must be reproducible and not overclaimed.

### Unlocks

- M6

---

## Stage M6 — Trading Playbook

**Owner:** strategy-agent

**Supporting agents:** paper-agent, notification-agent

**Controlled by:** prism-director

### Purpose

Produce the PRISM posterior-to-trading research playbook.

### Inputs

- backtests
- strategy reports
- signal diagnostics

### Required outputs

- methods
- alpha rationale
- proof sketches / properties where possible
- execution logic
- monitoring rules
- documentation

### Completion rule

Playbook must summarize what works, what fails, and under what assumptions.

### Unlocks

- real deployment research, if authorized

---

# 7. Merge Point Between DAGs

The two main branches merge at:

## Stage X1 — Real-Market Validation

**Owner:** prism-director

**Supporting agents:** modeling-agent, data-agent, market-agent, signal-agent, audit-agent

### Dependency rule

This stage should not begin until synthetic validation is sufficiently mature.

### Purpose

Test whether PRISM mechanisms and posterior logic remain useful in real market environments.

### Inputs

- synthetic validation results
- live market data
- posterior comparison tools

### Required outputs

- real-market evaluation reports
- documented deviations from synthetic assumptions
- updated limitations

### Unlocks

- advanced trading research
- publication extensions
- deployment planning

---

# 8. Director Control Logic

prism-director controls the DAG through the following rules.

## Rule 1 — Stage ownership

Every stage has exactly one primary owner.

## Rule 2 — Dependency enforcement

A downstream stage may not begin unless all required upstream conditions are met.

## Rule 3 — Failure routing

If a stage fails, the director must route work backward to the correct repair point.

Examples:

- bad synthetic data → return to R2
- run artifact failure → return to R3
- audit failure → return to R2 or R3 depending on cause
- signal inconsistency → return to M2 or M3

## Rule 4 — State updates

After each stage change, the director should update:

- SYSTEM_STATE.md
- relevant status logs
- experiment completion records

## Rule 5 — No silent advancement

No agent may mark a stage complete except through director approval.

---

# 9. Failure Loops

## Research failure loop

R2 Synthetic generation
↓
R3 Experiment execution
↓
R4 Audit
├── pass → R5
└── fail → back to R2 or R3

## Market failure loop

M1 Data ingestion
↓
M2 Market monitoring
↓
M3 Signal extraction
├── stable → M4
└── unstable → back to M1 or M2

## Strategy failure loop

M4 Strategy construction
↓
M5 Backtesting
├── promising → M6
└── weak / unstable → back to M3 or M4

---

# 10. Required State Checks Before Advancing

Before unlocking a new stage, the director must check:

## For research stages

- are standard artifacts present?
- are seeds deterministic?
- did audit pass?
- do outputs match the intended theorem / claim?

## For market stages

- is data ingestion stable?
- are market snapshots complete?
- are signals reproducible?
- are strategy assumptions explicit?

---

# 11. Current Recommended Next Path

Based on current system state, the recommended path is:

R0 governance confirmed
→ R1 model implementation stable
→ R2 synthetic generation
→ R3 full paper-suite execution
→ R4 audit validation
→ R5 paper artifacts
→ R6 tier review
→ then later M0–M6

Operationally, the immediate next major step is:

Run the full synthetic paper validation suite before advancing deeper into live-market or trading claims.

---

# 12. Minimal Director Resume Procedure

When prism-director resumes after a reset, it should:

1. read MEMORY.md
2. read MEMORY_ARCHITECTURE.md
3. read SYSTEM_STATE.md
4. read AGENT_REGISTRY.md
5. read WORKFLOW_DAG.md
6. identify last completed stage
7. verify dependencies
8. assign next tasks to the proper owner agent

---

# 13. Final Rule

The PRISM workflow is a directed acyclic graph under centralized control.

The graph defines:

- what must happen
- in what order
- under whose authority
- with which outputs

The controlling authority for all DAG progression is:

- **prism-director**

This file should be updated whenever:

- a new stage is added
- a dependency changes
- a workflow branch is introduced
- a merge point is redefined
