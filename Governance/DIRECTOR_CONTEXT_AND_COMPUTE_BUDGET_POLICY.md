# DIRECTOR_CONTEXT_AND_COMPUTE_BUDGET_POLICY.md

## Purpose

This policy reduces context-window exhaustion, Codex/API rate-limit pressure, and unnecessary high-reasoning usage across the PRISM system.

It establishes a simple architecture rule:

Reasoning should be concentrated in a small number of agents, while deterministic work should be executed through scripts, tools, and artifacts.

This policy is binding on prism-director.

---

## Core Architecture Rule

The PRISM system must separate work into two categories:

### 1. Inference / reasoning work

Use higher-reasoning models only when the task requires:

* cross-stage orchestration
* gate decisions
* statistical interpretation
* signal interpretation
* strategy logic
* risk framing
* research judgment

### 2. Deterministic / scripting work

Use code, tools, and artifacts rather than high-reasoning model calls when the task is:

* API crawling
* pagination
* schema validation
* CSV / JSON merging
* cursor persistence
* snapshot collection
* report routing
* artifact formatting
* environment checks
* package checks

---

## Model and Reasoning Allocation Rule

### High / xHigh reasoning should be reserved for:

* prism-director
* Kalshi Trading Strategy Agent (when actively doing strategy or risk reasoning)

### Medium / standard reasoning is sufficient for:

* Kalshi Signal Agent
* PRISM Backtesting & Risk

### Low / tool-first behavior is preferred for:

* Kalshi Data Agent
* Kalshi Market Agent
* Kalshi Notification Agent
* PRISM Documentation / Paper Writing
* PRISM Literature Review

---

## Director Compute Budget Rule

prism-director must actively minimize expensive reasoning usage by:

1. delegating deterministic tasks to worker agents
2. requiring artifacts instead of long narrative updates
3. using checkpoint summaries that reference artifact paths rather than reproducing full content
4. limiting the number of concurrently active reasoning-heavy sub-agents

### Recommended concurrency policy

At most 2 reasoning-heavy sub-agents should be active at the same time unless explicitly required by the user.

Examples of reasoning-heavy sub-agents:

* Kalshi Trading Strategy Agent
* Kalshi Signal Agent
* PRISM Backtesting & Risk

All other agents should prefer scripts/tools and short artifact-backed outputs.

---

## Context Preservation Rule

Agents must preserve state in artifacts, not in long conversational histories.

The director must prefer:

* RUN_MANIFEST.md
* SYSTEM_STATE.md
* artifact paths
* short checkpoint deltas

over long prose recap.

### Required director behavior

When resuming work, the director should read:

* RUN_MANIFEST.md
* SYSTEM_STATE.md
* relevant artifact reports

The director should not rely on long conversational recall when artifacts already exist.

---

## Stage-Specific Architecture Guidance

### M1 Contract Discovery

Primary mode: deterministic / scripted

Owner agents:

* Kalshi Data Agent

Director role:

* approve crawl policy
* inspect artifacts
* enforce sufficiency gate

### M2 Market Monitoring

Primary mode: deterministic / scripted

Owner agents:

* Kalshi Market Agent

Director role:

* enforce monitoring scope
* verify artifact outputs

### M3 Signal Alignment

Primary mode: mixed

Owner agents:

* Kalshi Signal Agent

Director role:

* inspect alignment artifacts
* approve readiness for update

### M4 Strategy Construction

Primary mode: inference / reasoning

Owner agents:

* Kalshi Trading Strategy Agent

Director role:

* review strategy logic
* enforce no-overclaiming

### M5 Reporting / Notification

Primary mode: deterministic / scripted

Owner agents:

* Kalshi Notification Agent

Director role:

* enforce EMAIL_REPORT_VALIDATION_LAYER.md

---

## No-Endless-Discovery Rule

The existence of additional API pages is not by itself justification for additional crawling.

Further crawling is only justified if downstream agents explicitly state that more data is needed for:

* Beta-Binomial sufficiency
* signal alignment
* monitoring depthIf data sufficiency for downstream work has been reached, additional discovery must stop.

---

## API Budget Rule

The director must prevent wasteful API use.

### Required API controls

* request budget per cycle
* no restart-from-head unless approved
* cursor persistence mandatory
* targeted crawl preferred over full crawl
* efficiency reporting required before approving more discovery

Recommended artifact:

* api_usage_report.json

---

## Checkpoint Compression Rule

All agent checkpoints should be short and structured.

### Preferred checkpoint format

* what changed
* artifact paths
* gate status
* blockers
* next required action

Agents should not repeat large prior context unless specifically asked.

---

## Director Enforcement Rule

The director must actively route tasks according to this policy.

If a deterministic task is being handled by a reasoning-heavy agent, the director should reroute it.

If too many reasoning-heavy agents are active at once, the director should serialize them.

If context is being carried in chat instead of artifacts, the director should redirect the team to artifact-backed state.

---

## Compliance Targets

A healthy run should satisfy the following:

* high/xhigh reasoning limited to director and strategy reasoning when needed
* deterministic Kalshi data tasks handled by scripted/tool-first agents
* M1/M2 output referenced through artifacts, not long recaps
* no full-crawl continuation without sufficiency justification
* no excessive parallel reasoning agents

---

## Final Rule

The PRISM system should use its most expensive reasoning only where it creates the most value.

Everything else should be pushed into scripts, tools, artifacts, and short structured checkpoints.
