# Dataset Lineage Report V2

## Enrichment improvement
- Legacy baseline join coverage (old logic): **1.2% (1/80)**.
- Baseline coverage under V2 logic remains **1.2% (1/80)** because 79 baseline tickers are not present in `contracts.json` snapshot.
- **Post-expansion effective join coverage** rises to **60.5% (121/200)** due to resolved-only additions selected from settlement registry rows that do have deterministic metadata linkage.

## Unknown accounting after expansion
- Missing metadata rows: **79/200**
- Unknown family rows: **0/200**
- Unknown category rows: **0/200**

## Missing-metadata vs genuine-thin-support separation
- Missing metadata = rows with null metadata linkage (`title` null), quantified above.
- Genuine thin support = low resolved observation depth regardless of metadata completeness, tracked in `CATEGORY_SUPPORT_AUDIT_V2.csv` via `support_depth`.
- In V2 outputs, thin-support is concentrated in `sports_nba_player_rebounds` (20 observations), while the dominant metadata-missing block remains legacy SGP baseline rows.
