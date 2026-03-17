# PHASE20_ALERT_POLICY

## Scope
Initial reliability alerting for **paper-mode only** operation. No live trading actions are authorized by this policy.

## Severity Levels
- **OK**: below warn threshold.
- **WARN**: above warn threshold; continue with heightened logging.
- **ALERT**: above alert threshold; require operator acknowledgement and tighter cadence checks.
- **SAFE_STOP**: above safe-stop threshold or fail-safe trigger; halt strategy outputs and move to protected mode.

## Escalation Rules
1. Evaluate all monitors every cycle.
2. Choose highest severity as global status.
3. If any critical monitor is missing required data and `fail_safe_on_missing=true`, escalate to SAFE_STOP.
4. If ALERT persists for 3 consecutive cycles, escalate to SAFE_STOP.

## Required Artifacts
- Decision JSON: `runs/phase20_reliability/decision.json`
- Monitor detail JSON: `runs/phase20_reliability/monitor_results.json`
- Human-readable sample: `Phase 20/PHASE20_ALERT_EXAMPLES.md`
