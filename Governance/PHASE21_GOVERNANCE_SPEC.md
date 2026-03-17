# PHASE21_GOVERNANCE_SPEC.md

## Phase 21 — Strategy Lifecycle and Research Routing Governance

### Objective
Implement deterministic lifecycle state transitions and quarantine/research routing so strategy status is auditable and operationally safe.

### Required deliverables
- `Phase 21/PHASE21_STRATEGY_STATE_MACHINE.md`
- `Phase 21/PHASE21_TRANSITION_RULES.csv`
- `Phase 21/PHASE21_LIFECYCLE_POLICY.md`
- `Phase 21/PHASE21_DASHBOARD_LIFECYCLE_MAPPING.csv`
- `Phase 21/PHASE21_PROMOTION_DEMOTION_AUDIT.md`
- `Phase 21/PHASE21_RESEARCH_ROUTING_RULES.md`
- `Phase 21/PHASE21_RESEARCH_QUEUE_STATE.csv`
- `Phase 21/PHASE21_QUARANTINE_LOG.csv`
- `Phase 21/PHASE21_AUTOMATION_EXECUTION_PROOF.md`
- `Phase 21/PHASE21_DELEGATION_LEDGER.md`

### Measurable acceptance criteria
1. State machine and transition rules cover OPERABLE/WATCH/REVISE/QUARANTINED/RETIRED plus research routes.
2. Lifecycle policy declares quarantine as blocking/fail-safe behavior.
3. Promotion/demotion audit and quarantine log provide traceable evidence of applied transitions.
4. Research routing rules and queue state are present and aligned with transition outcomes.
5. Automation execution proof demonstrates lifecycle artifacts are generated in run flow.

### No-overclaim and boundary language
- Lifecycle states indicate governance posture, not guaranteed performance quality.
- Promotion labels are not evidence of live readiness.
- **Hard boundary:** paper-only operation; no live execution authorization.
