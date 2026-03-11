# PHASE7_RECONCILIATION_MEMO

## Subject
Reconciliation of whitelist viability contradiction vs ingestion-trigger branch under $300 rebase.

## Contradiction Statement
- Statement S1: Whitelist core4 is deployable (policy-valid, restricted-go).
- Statement S2: Deployment may fail to sustain cadence without broader ingestion (throughput-fragile).

These appeared contradictory in prior framing.

## Reconciliation Logic
They evaluate different layers:
- **Layer 1 (governance eligibility):** whitelist determines what can be traded.
- **Layer 2 (operational feasibility):** ingestion breadth determines whether enough opportunities appear to trade reliably.

Hence S1 and S2 can both hold simultaneously.

## Unified Interpretation
- Current status: **eligible + fragile**.
- Correct decision: allow restricted-go now, but pre-authorize ingestion-trigger expansion plan.

## Required Expansion Branch (if triggered)
Concrete next markets for ingestion expansion:
1. sports_nba_player_rebounds
2. sports_sgp_crosscategory
3. sports_nba_player_threes
4. sports_nba_player_blocks
5. sports_nba_player_steals

Important: expansion starts in research ingestion only; placement still requires whitelist governance change.

## Capital-Risk Interaction Notes
At $300, friction (50 bps round-trip) and extreme prices (0.01-0.99) can materially distort outcomes unless:
- sizes are bounded,
- micro-band sizing haircut is applied,
- concurrency is capped,
- reserve capital is maintained.

## Conclusion
Contradiction resolved as a two-layer model mismatch, not a data integrity error. Phase7 adopts conditional feasibility with explicit contingency controls.