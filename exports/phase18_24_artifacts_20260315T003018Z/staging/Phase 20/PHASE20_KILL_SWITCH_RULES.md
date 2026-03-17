# PHASE20_KILL_SWITCH_RULES

## Trigger Classes
1. Any monitor hits SAFE_STOP threshold.
2. Critical monitor input missing with `fail_safe_on_missing=true`.
3. Unresolved critical alerts exceed threshold (`M007`).

## Kill-Switch Outcome
- `global_action = SAFE_STOP`
- `allow_strategy_output = false`
- `manual_reset_required = true`

## Reset Preconditions
- Root cause recorded.
- Two consecutive cycles below ALERT thresholds for all critical monitors.
- Operator acknowledgement logged in run artifact.

## Scope Guardrail
Kill switch blocks automated strategy outputs only. No live trading controls are assumed or claimed.
