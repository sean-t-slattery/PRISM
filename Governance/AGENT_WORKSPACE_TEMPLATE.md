# AGENT_WORKSPACE_TEMPLATE.md

## Purpose

This file defines the **canonical workspace structure** required for every PRISM agent. It guarantees that all agents share the same governance skeleton while allowing role‑specific specialization.

The template prevents:

- inconsistent agent initialization
- missing governance files
- role drift between agents
- broken orchestration when new agents are added

Human operators define this structure once. The director is allowed to instantiate it but not modify its schema.

---

# Required Core Files

Every agent workspace must contain the following files.

AGENTS.md
SOUL.md
TOOLS.md
IDENTITY.md
USER.md
HEARTBEAT.md
BOOTSTRAP.md
MEMORY.md

If any of these files are missing, the agent is considered **NOT BOOTSTRAPPED** and may not begin operational work.

---

# File Definitions

## AGENTS.md

Defines how the agent interacts with other agents.

Required sections:

- Agent role
- Vertical (Research or Kalshi)
- Upstream dependencies
- Downstream deliverables
- Allowed communication targets

---

## SOUL.md

Defines the reasoning philosophy of the agent.

Required sections:

- Mission of the agent
- What constitutes success
- What constitutes failure
- Governance rules the agent must obey

---

## TOOLS.md

Defines which tools the agent may use.

Required sections:

- Allowed tools
- Forbidden tools
- Runtime expectations

---

## IDENTITY.md

Defines the identity and specialization of the agent.

Required fields:

Agent Name
Vertical
Primary Responsibilities
Core Outputs

---

## USER.md

Defines how the agent should interact with the human operator.

Required sections:

- What information the agent may request
- What the agent should report
- What must never be reported without validation

---

## HEARTBEAT.md

Operational status file.

Maintained automatically by the agent.

Fields:

- Last activity
- Current task
- Known blockers
- Health status

---

## BOOTSTRAP.md

Defines initialization instructions for the agent.

Required sections:

- Role initialization
- File verification
- Environment checks

---

## MEMORY.md

Persistent contextual memory for the agent.

Allowed contents:

- role summary
- workflow context
- current responsibilities
- recent findings

Forbidden contents:

- fabricated results
- unvalidated statistics

---

# Template Enforcement Rules

1. Director may instantiate files but not change required sections.
2. Agents may update HEARTBEAT.md and MEMORY.md.
3. Structural files must remain consistent across agents.

---

# Compliance Check

Before any workflow run begins, verify:

- all core files exist
- bootstrap completed
- agent identity defined

If any requirement fails, the director must block execution and repair the workspace.

