# SUPPORT_VIABILITY_REPORT_V2

Generated: 2026-03-10 (America/Chicago)
Primary sources: `CATEGORY_SUPPORT_AUDIT_V2.csv`, `MARKET_FAMILY_COVERAGE_TABLE_V2.csv`, `SIMULATION_COVERAGE_REPORT_V2.csv`

## C7 refresh (transferability / coverage adequacy)

Resolved-first expanded universe snapshot:
- Resolved rows: **200**
- Families represented: **6**
- Categories represented: **2**
- Thin-support cells: **1** (`sports_nba_player_rebounds`, obs=20)
- Unknown-category bucket rows: **79** (`sports_sgp_crosscategory`)

Assessment:
- Coverage breadth improved vs baseline, but support is still concentrated and includes a large unknown/crosscategory block.
- **C7 status: FAIL / SOFT BLOCKER** under transferability quality expectations.

## Finite-sample binding notes
- Thin cell (n=20) is treated as unstable for transport claims.
- Unknown-category block prevents reliable regime/category transfer inference.

## Dependency status for other gate criteria
- C2 refreshed from leakage chain (see `LEAKAGE_FILTER_REPORT_V2.md`) and remains RED.
- C3 and C4 cannot be fully refreshed from current WS4 evidence package without WS3 optimization outputs (listed in generalization matrix V2).
