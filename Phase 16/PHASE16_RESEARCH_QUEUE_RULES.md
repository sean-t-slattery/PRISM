# Phase 16 — Research Queue Rules

## Mandatory routes
- **FIX_HERE**: improve candidate inside current context/family.
- **TRY_ELSEWHERE**: test candidate in a better-aligned or better-observed market context.
- **TRY_SOMETHING_NEW**: redesign family logic when failure is structural.

## Routing decision logic

### Route to FIX_HERE when
- failure is parameterization/sizing/gating error,
- transfer is acceptable but friction/support tuning is weak,
- architecture remains trade-data-first compliant.

### Route to TRY_ELSEWHERE when
- candidate shows partial edge but context concentration is high,
- aligned adjacent markets likely improve support depth and liquidity quality,
- non-aligned contexts are needed for robustness stress testing.

### Route to TRY_SOMETHING_NEW when
- failure mode is structural (e.g., threshold degeneracy, unstable router complexity),
- improvements would require fundamental redesign,
- existing family cannot meet $300 viability after bounded revisions.

## Queue guardrails
1. No candidate enters rerun queue without:
   - repo-native status = yes,
   - materially_distinct = yes,
   - small-cap feasibility score present,
   - explicit failure attribution present.
2. Trade-data-first features must remain primary ranking inputs.
3. Orderbook features may only be additive secondary modifiers.
4. Quarantined candidates cannot be promoted without satisfying unblock criteria.

## Priority policy
- P1: Promote candidates with viability >= 22 and no severe unresolved failure class.
- P2: Promote/revise candidates with viability 19–21 and clear remediation plan.
- P3: Revise candidates with viability 15–18, redesign first.
- P4: Quarantine/not-viable candidates (<15), no active promotion path.
