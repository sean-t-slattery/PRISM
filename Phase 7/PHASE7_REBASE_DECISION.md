# PHASE7_REBASE_DECISION

Decision enum: **REBASE_APPROVED_RESTRICTED_GO_CONDITIONAL**

## Decision
Approve $300 capital rebase for restricted-go operation with mandatory guardrails.

## Conditions
- Whitelist placement remains limited to:
  - sports_nba_player_points
  - sports_nba_spread
  - sports_nba_total_points
  - sports_nba_player_assists
- Price domain hard bounds: 0.01-0.99
- Fees/slippage must remain explicitly modeled at 10/15 bps per side
- Position sizing and concurrency limits from Phase7 policy are binding
- Ingestion expansion trigger must be active as contingency due fragility finding

## Rationale
Policy-level whitelist viability is intact; operational viability is contingent on sufficient qualified opportunity flow under small-capital constraints.

## Operational Posture
**Proceed in monitored restricted-go mode; do not grant broad-go.**