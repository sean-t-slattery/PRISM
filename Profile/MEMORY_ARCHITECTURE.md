# MEMORY_ARCHITECTURE.md

PRISM Research System — Agent Architecture Memory
Last Updated: 2026-03-07

---

# 1. Purpose of This File

MEMORY_ARCHITECTURE.md defines the persistent operational architecture of the PRISM research system.

This file exists so that:

- AI agents entering the workspace understand system design
- agents know which agents exist and what they do
- workflows can be resumed after session resets
- infrastructure decisions remain consistent

This file is not theoretical documentation.

It records:

- agent topology
- workflow DAGs
- infrastructure integrations
- experiment lifecycle
- research state

---

# 2. System Overview

PRISM is a multi-agent research platform designed to study market-based information aggregation and convert posterior distributions into trading signals.

The system has two primary operational domains:

**RESEARCH DOMAIN**
- model development, simulations, validation

**TRADING DOMAIN**
- market data, posterior extraction, strategy research

These domains operate concurrently but independently.

They are coordinated by:

- **prism-director**

---

# 3. Agent Topology

## Core Orchestration

### prism-director

**Role:** System orchestration and task delegation.

**Responsibilities:**

- assign work to verticals
- track experiment status
- coordinate pipelines
- ensure deliverables are produced
- maintain system state

**Note:** prism-director does not execute heavy computation.

---

# 4. Vertical Structure

The PRISM system is organized into two major verticals.

---

# Vertical 1 — Research & Modeling

**Purpose:** Develop and validate the PRISM inference model.

**Primary outputs:**

- theoretical documentation
- simulation experiments
- statistical validation
- research figures and tables

**Agents:**

### modeling-agent

**Responsibilities**

- implement model components
- maintain prior structures
- maintain Bayesian update code
- implement correction layers

### simulation-agent

**Responsibilities**

- generate synthetic markets
- simulate trader populations
- generate transaction-level trade streams

### experiment-agent

**Responsibilities**

- execute experiment scenarios
- run sweeps and parameter grids
- produce experiment outputs

Outputs must include:

- metrics_aggregated.csv
- tests.csv
- summary.json
- reliability_<model>.csv

These outputs correspond to the standardized experiment contract.

### audit-agent

**Responsibilities**

- enforce experiment validation gates
- verify calibration requirements
- detect statistical failures
- confirm reproducibility artifacts

Audit gating prevents premature claims of model performance.

### paper-agent

**Responsibilities**

- maintain the academic paper
- produce figures and tables
- ensure claims match empirical evidence

---

# Vertical 2 — Market Data & Trading

**Purpose:** Transform posterior signals into market insights and trading strategies.

**Agents:**

### data-agent

**Responsibilities**

- ingest external market data
- normalize market datasets
- store datasets for analysis

Sources include:

- Databento (financial market data)
- prediction market APIs

### market-agent

**Responsibilities**

- monitor prediction markets
- retrieve contracts and prices
- track volume and liquidity

Primary integration:

- Kalshi prediction markets

### signal-agent

**Responsibilities**

- convert market observations into signals
- compare PRISM posterior probabilities with market prices

**Outputs:**

- signal tables
- probability spreads
- mispricing indicators

### strategy-agent

**Responsibilities**

- develop trading rules
- simulate trading strategies
- perform backtesting

**Outputs:**

- strategy backtests
- risk metrics
- performance summaries

### notification-agent

**Responsibilities**

- send experiment completion alerts
- send trading signal alerts
- monitor system health

Delivery channel:

- email integration

---

# 5. Workflow DAG

The system operates through a structured workflow graph.

Research branch:

- simulation-agent
  -→ experiment-agent
    -→ audit-agent
      -→ paper-agent

Parallel trading/data branch:

- data-agent
  -→ market-agent
    -→ signal-agent
      -→ strategy-agent

The two branches interact during real-market validation.

---

# 6. Experiment Lifecycle

Every experiment follows the same lifecycle.

1. Scenario configuration
2. Synthetic market generation
3. Model execution
4. Metric computation
5. Statistical testing
6. Audit validation
7. Artifact generation

Artifacts include:

- metrics_aggregated.csv
- tests.csv
- summary.json
- audit.json

Synthetic validation is necessary before any real-market testing is allowed.

---

# 7. Data Infrastructure

## Synthetic Data

Primary dataset currently used.

Generated through:

- market_simulator.py

Synthetic experiments are used to test theoretical properties of the model before real market validation.

---

## Databento

**Purpose:** Access high-resolution financial market data.

**Future uses:**

- microstructure validation
- volatility modeling
- order book reconstruction

Databento is not currently used in synthetic experiments.

---

## Kalshi

Kalshi provides:

- real prediction market contracts
- market probabilities
- liquidity data

**Current integration status:**

- event discovery working
- contract retrieval working
- trading disabled

Trading is disabled because the account currently has no funds.

---

# 8. Dashboard Infrastructure

A monitoring dashboard is currently under development.

**Purpose:** Allow researchers to visualize:

- experiment diagnostics
- posterior paths
- regime weights
- model comparisons

Dashboard will eventually support:

- interactive charts
- posterior distributions
- regime animations
- experiment tracking

---

# 9. Current System State

Research pipeline status:

- model implementation: complete
- synthetic experiment framework: operational
- paper experiment suite: not yet run
- real market testing: not started
- dashboard: under development
- trading strategies: research stage

---

# 10. Failure Safeguards

Agents must follow these rules.

1. No theoretical definitions may be modified.
2. All experiments must produce standardized artifacts.
3. Claims must pass audit validation before being reported.
4. Synthetic validation must precede real data experiments.
5. Experiments must use deterministic seeds.

These safeguards prevent invalid conclusions.

---

# 11. Next Development Targets

Priority roadmap:

1. run full paper experiment suite
2. finish dashboard infrastructure
3. integrate real market data
4. begin posterior-based trading research
5. produce PRISM trading playbook

---

# 12. Long-Term Architecture

PRISM is intended to become:

- a reproducible research platform
- a trading signal engine
- a market microstructure research framework
- an academic publication system

---
