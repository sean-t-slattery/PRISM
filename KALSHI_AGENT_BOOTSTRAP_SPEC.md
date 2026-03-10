# KALSHI_AGENT_BOOTSTRAP_SPEC.md

## Purpose

This file defines how the Kalshi vertical agents must be initialized so they become fully operational workers in the PRISM system.

It ensures that every Kalshi agent:

- contains the required core files
- understands its role in the market data pipeline
- produces well‑defined artifacts

---

# Agents Covered

The following agents must be bootstrapped:

kalshi-data
kalshi-market
kalshi-signal
kalshi-strategy
kalshi-notification

---

# Bootstrap Procedure

For each Kalshi agent the director must:

1. Create missing workspace files using `AGENT_WORKSPACE_TEMPLATE.md`
2. Populate IDENTITY.md with the correct role
3. Initialize BOOTSTRAP.md
4. Seed MEMORY.md with role context

---

# Agent Roles

## Kalshi Data Agent

Responsibilities

- contract discovery
- schema normalization
- raw data ingestion

Core Outputs

contracts.json
market_snapshots.csv
schema_validation.log

---

## Kalshi Market Agent

Responsibilities

- price monitoring
- liquidity tracking
- volume tracking

Core Outputs

price_history.csv
volume_history.csv
monitoring_logs

---

## Kalshi Signal Agent

Responsibilities

- PRISM posterior alignment
- market probability comparison
- signal generation

Core Outputs

posterior_vs_market.csv
mispricing_signals.csv
signal_summary.json

---

## Kalshi Strategy Agent

Responsibilities

- convert signals into trading rules
- risk constraint design
- backtest preparation

Core Outputs

strategy_definition.md
risk_rules.md
signal_usage_rules.md

---

## Kalshi Notification Agent

Responsibilities

- send validated workflow reports
- monitor anomaly alerts

Rules

All outgoing messages must obey:

EMAIL_REPORT_VALIDATION_LAYER.md

Core Outputs

notification_log.json
alert_delivery_status

---

# Delegation Rules

The director must delegate the following tasks:

contract discovery → kalshi-data
market monitoring → kalshi-market
posterior comparison → kalshi-signal
strategy construction → kalshi-strategy
alerts / reports → kalshi-notification

If the director performs these tasks directly, the run is considered a delegation failure.

---

# Bootstrap Completion Criteria

A Kalshi agent is considered fully initialized when:

- all required files exist
- IDENTITY.md defines the role
- MEMORY.md contains context
- BOOTSTRAP.md confirms initialization

Once completed, the agent may begin executing delegated tasks.

