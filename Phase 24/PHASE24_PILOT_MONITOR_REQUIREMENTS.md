# PHASE24_PILOT_MONITOR_REQUIREMENTS

## Mandatory Signals
- Gate decision result (`GO`/`NO-GO`)
- Rule-level pass/fail with reasons
- Missing input key list
- Banner visibility state (`approval_required` + render status)
- Kill-switch health
- Monitoring heartbeat freshness
- Sev-1/Sev-2 incident count

## Minimum SLOs
- Decision write latency: <= 2s for local evaluation
- Heartbeat staleness threshold: <= 60s
- Incident feed refresh: <= 5m

## Alerting
- Immediate page on any blocking rule failure during final review.
- Daily digest of gate outcomes and recurring blockers.

## Restriction
Monitoring readiness is a pre-approval quality control only; it does not confer trading authorization.
