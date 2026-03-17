# PHASE23_LIVE_PILOT_CONSTRAINTS

## Current state
`LIVE_PILOT = BLOCKED`

## Preconditions required before any live pilot can be considered
1. Explicit user approval statement (exact wording or stronger).
2. Updated live-risk signoff matrix with named approvers and timestamps.
3. Revalidated pretrade and monitored-go controls on current data vintage.
4. Fresh trade placement decision changing status from NOT_APPROVED.
5. Explicit scope statement (markets, families, notional caps, stop conditions).

## Mandatory explicit approval text
> "I explicitly approve Phase 23 live-pilot activation for the scoped markets and controls listed in the latest signed packet."

## Additional hard constraints if approval is ever granted
- Start with smallest bounded cohort only.
- Immediate downgrade to paper mode on any boundary breach.
- No scope expansion without another explicit approval cycle.

## Prohibited assumption
Paper packet completeness is **not** equivalent to live pilot authorization.
