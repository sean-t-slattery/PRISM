# KALSHI_DEMO_OPERATOR_RUNBOOK

## Scope
One bounded websocket-assisted demo write-cycle validation (not production, not unrestricted demo trading).

## Current status
- Read-only remains ready.
- Write-path remains classified based on latest cycle fill/flatten evidence only.

## Key guarded execution
- env must be demo
- write gate explicit
- one bounded entry only (~$10)
- immediate flatten if entry fill occurs
- no exploratory second entry
