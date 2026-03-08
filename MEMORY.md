# PRISM Research Workspace Memory
Last Updated: 2026-03-07

---

# 1. Project Identity

**Project Name:** PRISM

**PRISM** stands for:

> Probabilistic Regime-Integrated Signal Model

PRISM is the evolution of the earlier research project **CAPOPM** (Crowd-Adjusted Parimutuel Option Pricing Model).

The system studies information aggregation from trading activity and attempts to extract posterior probability distributions of future events from transaction-level market data.

**Primary goals:**

1. Develop a Bayesian market-based inference model
2. Validate the model through synthetic experiments
3. Extend validation using real prediction markets and trading data
4. Convert posterior distributions into profitable trading strategies

The work is both:

- Academic research (journal-grade paper)
- Applied trading research

---

# 2. Current Theoretical Framework

The canonical framework currently implemented corresponds to **Phases 1–7** of the CAPOPM paper:

1. Structural prior
2. Hybrid prior (structural + ML)
3. Trader behavior / information model
4. Bayesian posterior update
5. Trade-to-evidence mapping
6. Behavioral + structural corrections
7. Evaluation metrics

The empirical validation program is organized into **Tiered experiments**:

- **Tier A — Mechanism validation**
- **Tier B — Theoretical consequence validation**
- **Tier C — Stress / falsification**
- **Tier D — Reproducibility artifacts**

These tiers mirror the logical structure of the CAPOPM paper and prevent premature claims.

**Synthetic validation is currently the only allowed data source for model evaluation.**

Real-market testing will come after synthetic validation passes paper-level gates.

---

# 3. Current Empirical Status

Phases 1–7 of the model have been implemented.

However:

- **No experiments have yet passed the full paper validation gates.**
- Current results are considered **smoke-level only**.

Synthetic experiments currently exist for:

- **A1 — Information efficiency**
- **A2 — Time to convergence**
- **A3 — Strategic timing attacks**

…but require full paper-suite runs with proper grid sizes and run counts.

---

# 4. Repository Structure

Core repository contains:

`src/capopm/`

- structural_prior.py
- hybrid_prior.py
- trader_model.py
- likelihood.py
- posterior.py
- pricing.py
- market_simulator.py

`corrections/`

- stage1_behavioral.py
- stage2_structural.py

`experiments/`

- a1–a3
- b1–b5

`scripts/`

- run_paper_suite.py
- registry.py
- runner.py

`results/`

- scenario directories
- metrics_aggregated.csv
- reliability tables
- tests.csv
- audit.json

Paper infrastructure:

- THEORY_APPENDIX.md
- PAPER_RUN_MANIFEST.json
- audit artifacts

---

# 5. Agent Vertical Architecture

The research system is organized into two verticals.

## Vertical 1 — Research / Modeling

**Responsibilities:**

- theoretical development
- simulation design
- experiment execution
- posterior analysis
- statistical testing
- paper development

**Key agents include:**

- prism-director
- experiment agents
- audit agents
- statistical testing agents
- paper writing agents

**Deliverables:**

- validated experiments
- statistical reports
- figures and tables
- theoretical documentation

## Vertical 2 — Market Data + Trading

**Responsibilities:**

- live market data ingestion
- prediction market monitoring
- posterior extraction
- strategy research
- backtesting
- trading infrastructure

**Key agents include:**

- data ingestion agents
- trading strategy agents
- backtesting agents
- exchange integration agents

**Deliverables:**

- cleaned market datasets
- posterior distribution estimates
- trading signals
- backtested strategies

---

# 6. External Integrations

## Databento Integration

**Purpose:** Provide high-resolution financial market data for future validation and strategy development.

**Uses include:**

- order book reconstruction
- trade-level microstructure analysis
- volatility modeling
- calibration against real markets

Databento is not currently used in the synthetic validation phase but will be used later for **real-market inference experiments**.

---

## Kalshi Integration

Kalshi is the primary real-world prediction market target for PRISM validation.

**Purpose:**

1. Obtain market probabilities
2. Track order flow
3. Monitor trading volume
4. Extract signal from market activity

Kalshi integration enables:

- real event probability tracking
- posterior comparison vs market prices
- live strategy deployment

**Current status:**

- Kalshi discovery endpoints integrated
- gateway container running
- event retrieval functioning
- trading disabled (account has no funds)

---

## Email Integration

Email integration exists for:

- automated alerts
- strategy notifications
- experiment completion reports
- error monitoring

This allows agents to send:

- status reports
- trading signals
- infrastructure warnings
