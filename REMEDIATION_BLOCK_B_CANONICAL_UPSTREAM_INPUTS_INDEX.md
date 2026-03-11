# REMEDIATION BLOCK B — Canonical Upstream Inputs Index

Generated: 2026-03-11T07:17:24Z
Run ID: `BLOCK_B_20260311T071724Z`

## Canonical input artifacts (Block B)

- `data/remediation/block_b/phase9_canonical_upstream_inputs.csv`
  - Deduplicated union of archived phase9 posterior inputs from:
    - `archive/remediation_block_a/data_phase9/prism-data/resolved_prism_posterior_kalshi_ready.csv`
    - `archive/remediation_block_a/data_phase9/prism-data/prism_posterior_kalshi_ready.csv`
  - One row per `market_id`, source-prioritized to resolved archive where duplicate.

- `data/remediation/block_b/kalshi_resolution_lookup.csv`
  - Read-only Kalshi `/markets/{market_id}` lookup outputs per canonical row.
  - Includes lookup success/failure and raw status/result payload fields.

- `data/remediation/block_b/remediated_resolution_enriched_dataset.csv`
  - Canonical upstream inputs enriched with Kalshi resolution lookup fields.
  - Contains both resolved and unresolved rows, with explicit `lookup_error` for failures.

- `data/remediation/block_b/remediated_resolved_dataset.csv`
  - Labeled subset (`resolved_label` in {0,1}) for Stage7 upstream resolved-evaluation inputs.

- `data/remediation/block_b/stats.json`
  - Machine-readable evidence summary (counts, coverage, p-distribution, label balance, missingness, paths).

## Stage7 remediated inputs materialization

- `runs/BLOCK_B_20260311T071724Z/stage7_remediated_inputs/UPSTREAM_INPUTS_ENRICHED.csv`
- `runs/BLOCK_B_20260311T071724Z/stage7_remediated_inputs/RESOLVED_MARKET_LABELS_REMEDIATED.csv`

These provide concrete canonical artifacts in run-scoped location for downstream Stage7 usage without weak/empty fallback dependence.
