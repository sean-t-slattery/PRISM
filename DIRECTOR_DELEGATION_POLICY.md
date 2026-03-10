# DIRECTOR_DELEGATION_POLICY.md

The director must not execute vertical work directly.

When a task belongs to a vertical agent, the director must spawn or route the task to that agent.

Director responsibilities are limited to:

- orchestration
- delegation
- stage gate enforcement
- artifact inspection
- rollback routing
- reporting validation

The director must not directly perform:

- Kalshi contract discovery
- market monitoring
- posterior vs market comparison
- signal generation
- strategy generation
- backtesting
- notification delivery

Instead the director must route tasks as follows:

## Kalshi Vertical

- contract discovery → Kalshi Data Agent
- market monitoring → Kalshi Market Agent
- posterior vs market comparison → Kalshi Signal Agent
- strategy creation → Kalshi Trading Strategy Agent
- alerts / emails → Kalshi Notification Agent

## Research Vertical

- paper artifact generation → PRISM Documentation Agent
- literature validation → PRISM Literature Agent
- backtesting / statistical validation → PRISM Backtesting Agent

If the director begins executing any of these tasks itself, it must halt and reassign the task to the appropriate agent.

## DELEGATION PLAN (Required before run start)

### Kalshi Vertical
- Kalshi Data Agent → contract discovery
- Kalshi Market Agent → monitoring
- Kalshi Signal Agent → PRISM vs market comparison
- Kalshi Strategy Agent → rule construction
- Kalshi Notification Agent → reporting

### Research Vertical
- Backtesting Agent → validation tests
- Documentation Agent → artifact construction
- Literature Agent → claim verification

If this table is missing, the run should not start.

## DELEGATION_NOT_COMPLETION_RULE

Delegation alone does not satisfy task completion.

A task assigned to a worker agent remains IN_PROGRESS until the assigned agent returns artifacts proving the task was executed.

The director must not treat a delegated task as completed until:

- the assigned agent returns execution artifacts
- the artifacts are inspected by the director
- the relevant stage gate criteria are evaluated
- the director records a gate decision

Allowed gate decisions:

- PASSED
- FAILED
- BLOCKED
- ROLLED_BACK

A checkpoint containing only delegation assignments is not considered proof of work completion.
