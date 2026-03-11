# PHASE7_FEASIBILITY_REPORT

## Question
Is whitelist-only restricted-go still feasible after rebasing capital from $100,000 to $300?

## Answer
**Feasible but fragile.**

## Why feasible
- Whitelist scope remains internally coherent (core4 families only).
- Conservative sizing ($15 base notional, 4 concurrent max) keeps deployment within loss-tolerant bounds.
- Friction costs are explicitly budgeted (50 bps round-trip).

## Why fragile
- At $300 capital, friction and fill variance consume a much larger share of expected edge.
- Small absolute ticket sizes increase sensitivity to missed fills and adverse microstructure.
- Throughput dependency is elevated: insufficient qualified opportunities in core4 can stall deployment.

## Explicit contradiction reconciliation
There is an apparent contradiction:
1. **Whitelist viability view:** core4 is deployable under restricted-go.
2. **Ingestion-trigger branch:** current ingest breadth may be insufficient, so effective deployment viability is fragile.

Reconciliation:
- Both statements are true under different predicates.
- Predicate A (policy eligibility): core4 is whitelist-valid for placement.
- Predicate B (operational throughput): ingestion coverage may be too sparse for stable cadence at $300.
- Therefore status is **CONDITIONALLY FEASIBLE**: allowed now, but durability depends on triggered ingestion expansion.

## Triggered ingestion expansion plan (required due fragility)
If any 7-day window has <12 qualified opportunities in core4, activate expansion branch:
- Add ingestion (research mode first) for:
  - sports_nba_player_rebounds
  - sports_sgp_crosscategory
  - sports_nba_player_threes
  - sports_nba_player_blocks
  - sports_nba_player_steals
- Promote to placement only after whitelist governance update and continuity checks.

## Concurrency and capital safety
- Max open positions: 4
- Max deployed: $120
- Reserve floor: $180
- Extreme price bands (0.01-0.05, 0.95-0.99) run at half size only

## Final feasibility classification
**RESTRICTED_GO_FEASIBLE_WITH_INGESTION_CONTINGENCY**