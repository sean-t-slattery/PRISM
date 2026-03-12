# Phase 15 Provenance Adjudication Report

## Adjudication
Legacy Stage10/11 evaluation is **not trusted** as a downstream authority because the canonical code path contains fallback-capable loaders and the remediated runner references paths that do not match the current repository layout.

## Inputs accepted for strict Phase 15
- candidate_csv: `Remediation/Block C/REMEDIATION_BLOCK_C_CANDIDATE_SET_FOR_RERUN.csv`
- candidate_sha256: `421f1840647a023049bdf9bd4a374b855eea5d4ddbd0f8dbc21bd5166d60c525`
- market_csv: `runs/BLOCK_B_20260311T071724Z/stage7_remediated_inputs/RESOLVED_MARKET_LABELS_REMEDIATED.csv`
- market_sha256: `119580cce74516994b4ca014ea20c02b4be711cf19e1d17f6e0f37c7c9f2a9a7`
- econ_csv: `Remediation/Block B/REMEDIATION_BLOCK_B_POSITION_SIZING_AND_EXPOSURE.csv`
- econ_sha256: `4f0bc3087d966ba21ea78a65f59c7068f82ece2ddfa582abc2289b0fdd57e52f`

## Rejected lineage claims
- Any claim depending on Stage10 `paper_desk._load_backtest` fallback to Stage6 scoring.
- Any claim depending on Stage11 fallback to `runs/<run_id>/stage7/STRATEGY_COMPARISON_TABLES.csv`.
- Any claim that the previous remediated Phase10 runner was already canonical, since its coded input paths do not match current Block B/C artifact locations.

## Input gate status
- issue: `none`
