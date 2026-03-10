# Resolved Expansion Targets V3 (Moderate, Resolved-First)

## Objective
Attempt one additional **moderate** resolved-first expansion that is not just same-category family growth:
- target >=2 non-basketball category additions (if available)
- target >=1 additional horizon profile (if available)

## Feasibility check (registry-constrained)
From finalized resolved registry (N=102,526):
- Non-basketball proxy availability exists:
  - tennis: 1,356 not-yet-ingested
  - hockey: 1,255 not-yet-ingested
  - soccer: 893 not-yet-ingested
- Additional horizon profile availability:
  - non-intraday rows: **0**
  - intraday rows: 102,526

## V3 targeted cohort (proposed)
**Size:** +60 markets (moderate)

**Composition (non-basketball breadth):**
- +20 inferred tennis
- +20 inferred hockey
- +20 inferred soccer

**Selection rule:**
1. finalized-only resolved rows
2. exclude already ingested tickers
3. inferred category proxy in {sports_tennis, sports_hockey, sports_soccer}
4. rank by `volume DESC`, then `liquidity DESC`
5. take top 20 per category

## Why this qualifies as breadth expansion
- Adds >=2 non-basketball categories (actually 3).
- Explicitly avoids treating more NBA-family depth as breadth.
- Uses resolved-first evidence path only.

## What cannot be satisfied from current registry
- Requirement for >=1 additional horizon profile is **not satisfiable** from current resolved registry snapshot.
- Exact proof: availability count outside intraday = **0**.

## Data-status annotation
- **Available + not yet ingested:** 60 selected targets from resolved registry with deterministic ticker match.
- **Data unavailable (for horizon diversity):** none available in source snapshot beyond intraday.
- **Data ambiguous (taxonomy):** selected rows are mostly crosscategory-combo contracts; category assignment is proxy-inferred from title legs, not first-class registry taxonomy.

## Execution note
This V3 expansion should be tracked as a breadth-improving but taxonomy-constrained step, with explicit caveat that horizon diversification requires new upstream resolved inventory (not just ingestion work).
