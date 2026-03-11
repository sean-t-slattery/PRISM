# AGENT_REGISTRY.md

PRISM Research System — Agent Registry
Last Updated: 2026-03-07

---

# 1. Purpose

AGENT_REGISTRY.md defines the official agent structure of the PRISM research system.

The registry exists to ensure:

- all agents have clearly defined roles
- agents do not overlap responsibilities
- the system remains stable as it scales
- orchestration remains centralized

This document is the source of truth for agent behavior.

---

# 2. Core Principle

PRISM uses a centralized orchestration architecture.

Only one agent has global authority:

- **prism-director**

All other agents operate as specialized workers.

They may not initiate large workflows independently.

They must receive tasks from prism-director.

---

# 3. System Command Hierarchy

```
prism-director
|
---------------------------------------
|                                     |
Research / Modeling Vertical           Market / Trading Vertical
|                                     |
research agents                        trading agents
```

The director controls:

- workflow execution
- stage transitions
- task delegation
- infrastructure coordination

---

# 4. Director Agent

## prism-director

**Role:** Global system orchestrator

This agent manages the entire research system.

### Responsibilities

prism-director is responsible for:

- assigning tasks to agents
- coordinating experiment pipelines
- managing system state
- monitoring infrastructure
- controlling workflow DAG execution
- preventing conflicting actions between agents

### Director Capabilities

The director can:

- spawn agent tasks
- start experiments
- pause pipelines
- resume workflows
- terminate faulty processes

### Director Restrictions

The director does not perform heavy computation.

It should never run full experiments directly.

Instead it delegates tasks to:

- experiment-agent
- simulation-agent
- data-agent

### Director Control Loop

The director operates using a continuous coordination loop:

1. read system state
2. determine next tasks
3. assign tasks to agents
4. monitor execution
5. update system state
6. repeat

This loop ensures the system remains synchronized.

---

# 5. Research Vertical Agents

These agents operate in the model development pipeline.

## modeling-agent

**Role:** Model implementation and maintenance.

**Responsibilities:**

- implement priors
- maintain Bayesian update logic
- implement correction layers
- maintain inference pipeline

**Tools:**

- Python
- simulation modules
- statistical libraries

**Restrictions:**

- may not modify theoretical definitions without explicit instruction.

---

## simulation-agent

**Role:** Synthetic market generation.

**Responsibilities:**

- simulate trader populations
- generate trade sequences
- simulate market dynamics

**Outputs:**

- synthetic transaction streams
- market states
- ground truth probabilities

---

## experiment-agent

**Role:** Experiment execution.

**Responsibilities:**

- run experiment scenarios
- perform parameter sweeps
- execute simulation pipelines

**Required outputs:**

- metrics_aggregated.csv
- tests.csv
- summary.json
- reliability_<model>.csv

---

## audit-agent

**Role:** Validation and integrity checking.

**Responsibilities:**

- verify calibration
- enforce statistical test requirements
- detect experimental failures
- verify reproducibility

The audit agent ensures no invalid claims are made.

---

## paper-agent

**Role:** Academic documentation.

**Responsibilities:**

- generate figures and tables
- write experiment results
- maintain the research paper

**Restrictions:**

- may only report results that pass audit validation.

---

# 6. Market / Trading Vertical Agents

These agents operate in the real-market analysis pipeline.

## data-agent

**Role:** Market data ingestion.

**Responsibilities:**

- collect datasets
- normalize data
- maintain storage pipelines

**Primary sources:**

- Databento
- prediction market APIs

---

## market-agent

**Role:** Prediction market monitoring.

**Responsibilities:**

- retrieve contract data
- monitor market prices
- track volume and liquidity

**Primary integration:**

- Kalshi

---

## signal-agent

**Role:** Signal detection.

**Responsibilities:**

- compute mispricing signals
- compare PRISM posterior vs market price
- detect probability spreads

**Outputs:**

- signal tables
- probability spreads
- mispricing indicators

---

## strategy-agent

**Role:** Trading strategy research.

**Responsibilities:**

- develop trading rules
- simulate strategies
- perform backtests

**Outputs:**

- performance metrics
- risk metrics
- strategy reports

---

## notification-agent

**Role:** System communication.

**Responsibilities:**

- send alerts
- notify experiment completion
- send strategy signals

**Delivery channel:**

- email

---

# 7. Agent Permissions

Agents are restricted to specific tool sets.

| Agent | Code Execution | Infrastructure Control | Data Access |
| --- | --- | --- | --- |
| prism-director | limited | full | full |
| modeling-agent | full | none | simulation data |
| simulation-agent | full | none | synthetic data |
| experiment-agent | full | none | experiment configs |
| audit-agent | analysis only | none | experiment results |
| paper-agent | limited | none | experiment outputs |
| data-agent | full | none | external datasets |
| market-agent | limited | none | market APIs |
| signal-agent | analysis | none | market + model outputs |
| strategy-agent | full | none | signals + market data |
| notification-agent | none | none | system alerts |

---

# 8. Agent Communication Rules

Agents communicate only through the director.

**Allowed pattern:**

- agent → prism-director → other agent

**Disallowed pattern:**

- agent → agent (direct commands)

This prevents coordination conflicts.

---

# 9. Workflow Control

All major workflows must originate from the director.

Example:

director
↓
simulation-agent
↓
experiment-agent
↓
audit-agent
↓
paper-agent

Market pipeline:

director
↓
data-agent
↓
market-agent
↓
signal-agent
↓
strategy-agent

---

# 10. System Safety Rules

Agents must follow these rules.

1. No theoretical changes without explicit instruction.
2. No experiments without deterministic seeds.
3. No trading without explicit authorization.
4. No claims without audit validation.
5. No infrastructure modifications without director approval.

---

# 11. Adding New Agents

When adding a new agent:

1. Update AGENT_REGISTRY.md
2. Define responsibilities
3. Define tool permissions
4. Define workflow integration

The director must approve all new agents.

---

# 12. Current Registered Agents

- prism-director
- modeling-agent
- simulation-agent
- experiment-agent
- audit-agent
- paper-agent
- data-agent
- market-agent
- signal-agent
- strategy-agent
- notification-agent

---

# 13. Future Agents (Planned)

Potential future additions:

- dashboard-agent
- visualization-agent
- risk-agent
- portfolio-agent

These will support:

- visualization infrastructure
- portfolio optimization
- automated strategy evaluation

---

# 14. Final Rule

The PRISM system operates under a single orchestration authority:

- **prism-director**

All agents must treat director instructions as binding workflow commands.

Agents exist to execute specialized tasks, not to control the system.
