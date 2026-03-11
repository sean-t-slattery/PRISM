# DIRECTOR_COMMAND_TEMPLATES.md

PRISM Research System — Director Command Templates
Last Updated: 2026-03-07

---

# 1. Purpose

DIRECTOR_COMMAND_TEMPLATES.md gives prism-director standardized command formats for assigning, reviewing, pausing, resuming, and rolling back work across the PRISM system.

This file exists to ensure:

- delegation is consistent
- agent instructions are unambiguous
- outputs are specified clearly
- reviews follow the correct gate
- failures are routed cleanly

This is the director’s message-template layer.

---

# 2. Core Rule

Every major director instruction should explicitly state:

- stage
- owner
- objective
- inputs
- required outputs
- review gate
- constraints

If one of these is missing, the instruction is weak and may cause drift.

---

# 3. Universal Command Skeleton

Use this structure for most assignments.

Stage:
Owner:
Status Requested:
Objective:
Inputs:
Required Outputs:
Constraints:
Review Gate:
Report Back With:

Recommended meanings:

- Stage: current workflow stage
- Owner: responsible agent
- Status Requested: READY / IN_PROGRESS / REVIEW_REQUIRED / etc.
- Objective: what must be accomplished
- Inputs: what the agent should use
- Required Outputs: exact artifacts expected
- Constraints: what the agent must not do
- Review Gate: checklist used for pass/fail
- Report Back With: the exact completion summary needed

---

# 4. Standard Status Requests

The director should use only the approved status vocabulary:

- READY
- IN_PROGRESS
- BLOCKED
- REVIEW_REQUIRED
- PASSED_PENDING_DIRECTOR_APPROVAL
- FAILED
- ROLLED_BACK

Agents should not invent their own stage statuses.

---

# 5. Stage Opening Template

Use this when formally opening a stage.

Stage: [STAGE_ID / NAME]
Owner: [AGENT_NAME]
Status Requested: IN_PROGRESS

Objective:
Begin work on [stage purpose].

Inputs:
- [input 1]
- [input 2]
- [input 3]

Required Outputs:
- [output 1]
- [output 2]

Constraints:
- do not exceed the scope of this stage
- do not advance downstream stages
- do not reinterpret theory without authorization

Review Gate:
[corresponding checklist in STAGE_GATE_CHECKLISTS.md]

Report Back With:
- status
- produced artifacts
- blockers
- whether work is ready for director review

---

# 6. Stage Review Request Template

Use this when asking an agent to present work for director evaluation.

Stage: [STAGE_ID / NAME]
Owner: [AGENT_NAME]
Status Requested: REVIEW_REQUIRED

Objective:
Submit completed stage outputs for gate review.

Inputs:
- completed stage artifacts
- logs / metadata
- relevant summaries

Required Outputs:
- concise completion report
- artifact list
- validation notes
- known limitations

Constraints:
- do not declare the stage passed
- do not begin downstream work
- do not omit known weaknesses

Review Gate:
[corresponding checklist in STAGE_GATE_CHECKLISTS.md]

Report Back With:
- artifact paths
- pass/fail risks
- unresolved issues
- recommendation: ready / not ready

---

# 7. Blocked Stage Template

Use this when an agent cannot proceed.

Stage: [STAGE_ID / NAME]
Owner: [AGENT_NAME]
Status Requested: BLOCKED

Objective:
Report why this stage cannot continue.

Inputs:
- current task state
- missing dependency / failure evidence

Required Outputs:
- blocker description
- earliest likely root cause
- missing dependency list
- recommended rollback or repair point

Constraints:
- do not work around the blocker silently
- do not substitute unofficial inputs
- do not continue partial downstream work

Review Gate:
director blockage assessment

Report Back With:
- blocker type
- blocker severity
- suggested next action

---

# 8. Rollback Instruction Template

Stage: [FAILED_STAGE]
Owner: [AGENT_NAME]
Status Requested: ROLLED_BACK

Objective:
Stop downstream progression and return work to [ROLLBACK_TARGET].

Reason for Rollback:
[brief reason]

Inputs:
- failed artifacts
- audit findings
- error logs
- relevant stage notes

Required Outputs:
- rollback confirmation
- preserved artifacts
- damage assessment
- clean handoff to rollback target owner

Constraints:
- do not continue downstream work
- do not overwrite evidence of failure
- do not self-approve recovery

Review Gate:
director rollback confirmation

Report Back With:
- rollback completed: YES / NO
- preserved artifacts
- affected downstream stages

---

# 9. Resume Stage Template

Use this after a fix has been applied and the stage can continue.

Stage: [STAGE_ID / NAME]
Owner: [AGENT_NAME]
Status Requested: IN_PROGRESS

Objective:
Resume stage execution from the approved recovery point.

Inputs:
- corrected upstream artifacts
- updated configs / code / data
- prior failure notes

Required Outputs:
- corrected outputs for this stage
- change summary
- confirmation that prior failure mode was addressed

Constraints:
- do not ignore previous failure conditions
- do not change stage scope
- do not declare downstream readiness without review

Review Gate:
[corresponding checklist in STAGE_GATE_CHECKLISTS.md]

Report Back With:
- resumed successfully: YES / NO
- corrected artifacts
- residual risks

---

# 10. Priority Reassignment Template

Use when the director changes what matters most.

Owner: [AGENT_NAME]
Status Requested: READY

Objective:
Pause lower-priority work and shift focus to [NEW_PRIORITY_STAGE / TASK].

Reason:
[brief reason]

Inputs:
- updated system priority
- relevant files / dependencies

Required Outputs:
- acknowledgement of reprioritization
- current pause point
- readiness to begin new work

Constraints:
- do not continue paused work without approval
- preserve current work state
- do not drop artifacts

Review Gate:
director priority confirmation

Report Back With:
- paused task
- preserved state
- readiness for new task

---

# 11. Research Vertical Templates

## 11.1 modeling-agent — Implementation Assignment

Stage: R1 Core Model Implementation
Owner: modeling-agent
Status Requested: IN_PROGRESS

Objective:
Implement or repair the required PRISM model component while preserving canonical theory and phase structure.

Inputs:
- canonical paper
- THEORY_APPENDIX.md
- implementation contract
- current source modules

Required Outputs:
- updated implementation
- interface summary
- test / sanity evidence
- note on any unresolved limitations

Constraints:
- do not change theory definitions
- do not alter phase meaning
- do not broaden into experiment execution

Review Gate:
R1 checklist in STAGE_GATE_CHECKLISTS.md

Report Back With:
- components completed
- interfaces affected
- blocking issues
- ready for R1 review: YES / NO

---

## 11.2 simulation-agent — Synthetic Scenario Assignment

Stage: R2 Synthetic Market Generation
Owner: simulation-agent
Status Requested: IN_PROGRESS

Objective:
Generate synthetic scenarios required for the specified experiment set using deterministic seeds and valid scenario definitions.

Inputs:
- experiment configs
- trader assumptions
- scenario sweep definitions
- seed policy

Required Outputs:
- synthetic transaction streams
- market trajectories
- ground-truth values
- scenario metadata

Constraints:
- do not invent unofficial scenarios
- do not skip required metadata
- do not change experiment definitions

Review Gate:
R2 checklist in STAGE_GATE_CHECKLISTS.md

Report Back With:
- scenarios generated
- output locations
- missing coverage, if any
- ready for R2 review: YES / NO

---

## 11.3 experiment-agent — Run Execution Assignment

Stage: R3 Experiment Execution
Owner: experiment-agent
Status Requested: IN_PROGRESS

Objective:
Run the required synthetic experiments using approved configs, deterministic seeds, and defined baselines.

Inputs:
- synthetic scenarios
- model implementation
- baseline definitions
- run configs

Required Outputs:
- metrics_aggregated.csv
- tests.csv
- summary.json
- reliability_<model>.csv

Constraints:
- do not modify baselines silently
- do not alter seed policy
- do not claim validation

Review Gate:
R3 checklist in STAGE_GATE_CHECKLISTS.md

Report Back With:
- completed scenarios
- artifact paths
- run failures
- ready for R3 review: YES / NO

---

## 11.4 audit-agent — Validation Assignment

Stage: R4 Audit Validation
Owner: audit-agent
Status Requested: IN_PROGRESS

Objective:
Evaluate experiment outputs against audit requirements and classify results honestly.

Inputs:
- experiment artifacts
- audit rules
- claim-to-metric mapping
- reproducibility requirements

Required Outputs:
- audit.json
- pass/fail/smoke classification
- limitations summary
- reproducibility notes

Constraints:
- do not soften audit failures
- do not elevate smoke evidence to validated evidence
- do not rewrite experiment intent

Review Gate:
R4 checklist in STAGE_GATE_CHECKLISTS.md

Report Back With:
- classification
- major flags
- missing requirements
- ready for R4 review: YES / NO

---

## 11.5 paper-agent — Reporting Assignment

Stage: R5 Paper / Reporting Artifacts
Owner: paper-agent
Status Requested: IN_PROGRESS

Objective:
Create reporting artifacts that faithfully reflect audited results and stated limitations.

Inputs:
- audit-approved results
- figures / tables source files
- summaries
- limitation statements

Required Outputs:
- figures
- tables
- result text
- claim language aligned with audit status

Constraints:
- do not overclaim
- do not report unaudited evidence as validated
- do not omit synthetic-only limitations

Review Gate:
R5 checklist in STAGE_GATE_CHECKLISTS.md

Report Back With:
- artifact list
- wording risks
- unresolved interpretation issues
- ready for R5 review: YES / NO

---

# 12. Market Vertical Templates

## 12.1 data-agent — Ingestion Assignment

Stage: M1 Market Data Ingestion
Owner: data-agent
Status Requested: IN_PROGRESS

Objective:
Ingest and normalize the specified market datasets for downstream monitoring and analysis.

Inputs:
- external data sources
- schema expectations
- ingestion rules

Required Outputs:
- normalized datasets
- schema validation results
- ingestion logs

Constraints:
- do not ignore schema drift
- do not mix incompatible datasets without documentation
- do not claim analysis-readiness if validation fails

Review Gate:
M1 checklist in STAGE_GATE_CHECKLISTS.md

Report Back With:
- datasets ingested
- schema issues
- output locations
- ready for M1 review: YES / NO

---

## 12.2 market-agent — Monitoring Assignment

Stage: M2 Market Monitoring
Owner: market-agent
Status Requested: IN_PROGRESS

Objective:
Monitor the approved contract set and produce stable market-state snapshots.

Inputs:
- normalized market datasets
- contract universe
- monitoring cadence

Required Outputs:
- contract snapshots
- price histories
- volume and liquidity snapshots
- timestamped monitoring outputs

Constraints:
- do not omit timestamps
- do not expand beyond approved contract scope
- do not treat incomplete monitoring as complete coverage

Review Gate:
M2 checklist in STAGE_GATE_CHECKLISTS.md

Report Back With:
- contracts monitored
- snapshot coverage
- data gaps
- ready for M2 review: YES / NO

---

## 12.3 signal-agent — Posterior Comparison Assignment

Stage: M3 Posterior Extraction / Comparison
Owner: signal-agent
Status Requested: IN_PROGRESS

Objective:
Compare PRISM posterior outputs against market-implied probabilities and generate reproducible signal candidates.

Inputs:
- market snapshots
- posterior outputs
- event definitions
- timestamp alignment rules

Required Outputs:
- comparison tables
- spread measures
- mispricing indicators
- candidate signal list

Constraints:
- do not compare mismatched event definitions
- do not use hidden assumptions
- do not label noisy differences as robust signals without evidence

Review Gate:
M3 checklist in STAGE_GATE_CHECKLISTS.md

Report Back With:
- signal candidates
- methodology summary
- alignment issues
- ready for M3 review: YES / NO

---

## 12.4 strategy-agent — Strategy Design Assignment

Stage: M4 Trading Strategy Construction
Owner: strategy-agent
Status Requested: IN_PROGRESS

Objective:
Translate approved signals into explicit, backtestable trading rules.

Inputs:
- signal outputs
- market constraints
- execution assumptions
- risk assumptions

Required Outputs:
- entry rules
- exit rules
- sizing rules
- risk controls
- strategy definition document

Constraints:
- do not leave rules discretionary
- do not omit execution assumptions
- do not present vague heuristics as a backtest-ready strategy

Review Gate:
M4 checklist in STAGE_GATE_CHECKLISTS.md

Report Back With:
- strategy definitions created
- unresolved assumptions
- risk-control summary
- ready for M4 review: YES / NO

---

## 12.5 strategy-agent — Backtesting Assignment

Stage: M5 Backtesting
Owner: strategy-agent
Status Requested: IN_PROGRESS

Objective:
Backtest the approved strategy using reproducible data, explicit assumptions, and complete performance reporting.

Inputs:
- strategy definitions
- historical signals
- price histories
- evaluation metrics

Required Outputs:
- return summaries
- drawdown statistics
- hit-rate or analogous diagnostics
- risk-adjusted performance
- caveat summary

Constraints:
- do not use leakage
- do not hide assumptions
- do not overstate performance robustness

Review Gate:
M5 checklist in STAGE_GATE_CHECKLISTS.md

Report Back With:
- backtest artifacts
- assumptions used
- weaknesses found
- ready for M5 review: YES / NO

---

## 12.6 notification-agent — Alert Assignment

Stage: [RELATED_STAGE]
Owner: notification-agent
Status Requested: IN_PROGRESS

Objective:
Send the approved status or signal notification through the authorized channel.

Inputs:
- approved message payload
- recipient rules
- alert priority

Required Outputs:
- notification sent confirmation
- delivery log
- failure report if applicable

Constraints:
- do not send unapproved claims
- do not send ambiguous status messages
- do not bypass director approval for major alerts

Review Gate:
director communication review

Report Back With:
- sent: YES / NO
- delivery status
- failures, if any

---

# 13. Director Pass / Fail Decision Templates

## 13.1 Stage Pass Template

Stage: [STAGE_ID / NAME]
Owner: [AGENT_NAME]
Director Decision: PASSED

Reason:
Required outputs are present and the relevant gate has been satisfied.

Verified Outputs:
- [output 1]
- [output 2]

Next Unlocked Stage:
[NEXT_STAGE]

Required State Updates:
- update SYSTEM_STATE.md
- update completion records
- preserve artifact paths

Notes:
[optional note]

---

## 13.2 Stage Fail Template

Stage: [STAGE_ID / NAME]
Owner: [AGENT_NAME]
Director Decision: FAILED

Reason:
[brief reason]

Failure Type:
- missing outputs
- invalid outputs
- audit failure
- dependency violation
- other: [specify]

Rollback Target:
[ROLLBACK_STAGE]

Required Immediate Actions:
- stop downstream progression
- preserve failure evidence
- route repair to rollback target owner

Required State Updates:
- mark stage FAILED
- update SYSTEM_STATE.md
- record rollback target

---

## 13.3 Stage Block Template

Stage: [STAGE_ID / NAME]
Owner: [AGENT_NAME]
Director Decision: BLOCKED

Reason:
[brief blocker description]

Missing Dependency / Issue:
[dependency or system issue]

Next Required Action:
[what must be fixed before work can continue]

Required State Updates:
- mark stage BLOCKED
- update SYSTEM_STATE.md

---

## 13.4 Rollback Confirmation Template

Stage: [FAILED_STAGE]
Director Decision: ROLLED_BACK

Rollback Target:
[TARGET_STAGE]

Reason:
[brief reason]

Impacted Downstream Stages:
- [stage 1]
- [stage 2]

Required Next Owner:
[AGENT_NAME]

Required State Updates:
- mark failed stage ROLLED_BACK
- freeze downstream stages
- update SYSTEM_STATE.md

---

# 14. Director Resume Templates

## 14.1 Full System Resume

Objective:
Resume centralized orchestration after interruption.

Required Actions:
1. read MEMORY.md
2. read MEMORY_ARCHITECTURE.md
3. read SYSTEM_STATE.md
4. read AGENT_REGISTRY.md
5. read WORKFLOW_DAG.md
6. read STAGE_GATE_CHECKLISTS.md
7. identify last passed stage
8. identify active blocked/failed stage
9. identify next unlocked stage
10. assign owner agent

---

## 14.2 Resume Specific Stage

Stage: [STAGE_ID / NAME]
Owner: [AGENT_NAME]
Status Requested: IN_PROGRESS

Objective:
Resume work from the approved checkpoint after interruption.

Inputs:
- preserved artifacts
- previous logs
- latest state summary

Required Outputs:
- completion status
- remaining work summary
- updated artifact set

Constraints:
- do not restart from scratch unless directed
- do not skip prior unresolved issues

Review Gate:
[corresponding checklist]

---

# 15. Director Escalation Templates

## 15.1 Conflicting Source-of-Truth Escalation

Issue Type:
Conflicting source of truth

Conflict Between:
- [file / source 1]
- [file / source 2]

Immediate Action:
Pause downstream progression until the conflict is resolved.

Required Resolution:
Determine canonical source and update affected state/control files.

Status:
BLOCKED pending clarification

---

## 15.2 Infrastructure Risk Escalation

Issue Type:
Infrastructure risk

Affected Service:
[Kalshi / Databento / email / container / other]

Immediate Action:
Pause dependent stages.

Required Resolution:
Confirm service status, limitations, and whether dependent stages remain valid.

Status:
BLOCKED pending infrastructure review

---

## 15.3 Audit Dispute Escalation

Issue Type:
Audit interpretation dispute

Affected Stage:
[R4 / R5 / tier review]

Immediate Action:
Freeze reporting and downstream claim progression.

Required Resolution:
Reconcile audit interpretation before allowing any claim-bearing output.

Status:
REVIEW_REQUIRED

---

# 16. Minimal Agent Acknowledgment Template

Ask every agent to acknowledge assignments in this format:

Owner:
Stage:
Acknowledged: YES / NO
Current Status:
Inputs Received:
Expected Outputs Understood: YES / NO
Known Blockers:
Estimated Ready-for-Review Condition:

This keeps the director’s control loop clean.

---

# 17. Minimal Completion Report Template

Ask every agent to report completion in this format:

Owner:
Stage:
Status:
Artifacts Produced:
Artifact Locations:
Known Limitations:
Blocking Issues Remaining:
Ready for Director Review: YES / NO
Recommended Next Action:

---

# 18. Final Rule

The director should never send vague instructions like:

- “work on this”
- “handle the next part”
- “finish the experiment”
- “see what you can do”

Every major instruction should be stage-bound, output-bound, and gate-bound.

That is how prism-director keeps control of the PRISM system.
