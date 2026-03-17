# PHASE18_GOVERNANCE_SPEC.md

## Phase 18 — Automation Entrypoint, Scheduling, and Evidence Durability

### Objective
Operationalize the paper-desk cycle with deterministic automation entrypoints, scheduler traceability, and durable run evidence.

### Required deliverables
- `Phase 18/PHASE18_AUTOMATION_ENTRYPOINT_INDEX.csv`
- `Phase 18/PHASE18_CRON_TASK_REGISTRY.csv`
- `Phase 18/PHASE18_SCHEDULED_RUN_REGISTRY.csv`
- `Phase 18/PHASE18_CRON_EXECUTION_PROOF.md`
- `Phase 18/PHASE18_DAILY_RUN_SUMMARY_SAMPLE.md`
- `Phase 18/PHASE18_PHASE19_21_INTEGRATION_NOTES.md`
- `Phase 18/PHASE18_REPO_CODE_AUDIT.md`

### Measurable acceptance criteria
1. Canonical automation entrypoint is indexed and traceable to scheduler tasks.
2. At least one execution proof shows end-to-end run evidence (trigger, status, and artifacts).
3. Scheduled task registry and run registry are both present and non-empty.
4. Integration notes explicitly connect Phase 18 run outputs to downstream state/reliability/lifecycle lanes.
5. Repo code audit records pass/fail findings for entrypoint reliability behaviors.

### No-overclaim and boundary language
- This phase validates automation plumbing and evidence durability only.
- Presence of automation artifacts does **not** claim strategy profitability, readiness for live execution, or production approval.
- **Hard boundary:** paper-only operation; no live order placement or broker mutation.
