# PHASE20_SAFE_STOP_AND_DEGRADE_POLICY

## Degrade Mode (Reversible)
Trigger when severity is WARN/ALERT on non-terminal conditions.

### Degrade Actions
- Increase polling interval (reduce decision cadence by 2x).
- Disable non-essential strategy branches.
- Keep risk output read-only (paper recommendations only).
- Record `degraded_mode=true` in decision artifact.

## Safe-Stop Mode (Terminal until manual reset)
Trigger when severity is SAFE_STOP or fail-safe conditions fire.

### Safe-Stop Actions
- Block strategy decision publication for the cycle.
- Freeze new intervention recommendations except "hold/stand down".
- Emit kill-switch status with reasons.
- Require manual operator reset via documented runbook before re-entry.

## Fail-Safe Conditions
- Missing critical metric source.
- Corrupt/invalid monitor payload.
- Contradictory critical signals at or above alert level.

## Non-goal
This policy does **not** execute broker/live exchange orders.
