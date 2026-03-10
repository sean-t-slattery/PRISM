# ALPHA_SHORTLIST_V2

Generated: 2026-03-10 (Phase 5 Pass 3, Workstream 5)

## Objective
Produce a **support-aware, breadth-aware, continuity-aware** shortlist from current Phase 5 resolved artifacts (V2 tables), rather than ranking by raw ROI alone.

## Data Sources (current-first)
- `Phase 5/Data Tables/CATEGORY_SUPPORT_AUDIT_V2.csv`
- `Phase 5/Data Tables/MARKET_FAMILY_COVERAGE_TABLE_V2.csv`
- `Phase 5/Data Tables/SIMULATION_COVERAGE_REPORT_V2.csv`

## Ranking Method (Support-Adjusted)
Composite score per family:
- **Support (38%)**: observations + support_depth
- **Breadth (27%)**: unique_events + unique_markets
- **Continuity (20%)**: global linkage basis (75%) + liquidity profile adjustment
- **Artifact alpha risk (15%)**: LOW/MEDIUM/HIGH penalty

### Tiering Rules
- `near_deployable_candidate`: score >= 0.50 and non-high-risk, scoped profile
- `research_worthy`: score >= 0.42, but below near-deployable threshold
- `unusable_but_interesting`: low score **or** structurally unscoped profile (unknown horizon/liquidity)

Global override: `C5_HARD_FAIL_CONTINUITY_INCOMPLETE` applies to **all** candidates (continuity complete = FALSE).

## Shortlist Output (ranked)
1. **sports_nba_player_points** — near_deployable_candidate (blocked by C5)
2. **sports_nba_spread** — near_deployable_candidate (blocked by C5)
3. **sports_nba_total_points** — near_deployable_candidate (blocked by C5)
4. **sports_nba_player_assists** — near_deployable_candidate (blocked by C5)
5. **sports_sgp_crosscategory** — unusable_but_interesting (unknown profile despite deep support)
6. **sports_nba_player_rebounds** — unusable_but_interesting (thin support + high artifact alpha risk)

Detailed scored table:  
`/home/node/.openclaw/workspace/prism-data/SHORTLIST_SUPPORT_ADJUSTED_RANKINGS.csv`

## Interpretation
- The strongest actionable cluster is NBA points/spread/totals/assists.
- Crosscategory SGP has large support count but remains structurally unscoped (unknown horizon/liquidity), so it is explicitly **not deployment-ready**.
- Current gate state remains **TERMINAL_NO_TRADE** due to continuity hard fail (C5), independent of relative family ranking.
