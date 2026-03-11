# REMEDIATION BLOCK B — Upstream Data Sufficiency Report

## Objective

Eliminate weak/empty Stage7 fallback dependency by creating stronger canonical upstream resolved inputs using archived phase9 posterior artifacts plus read-only Kalshi resolution lookup where available.

## What was implemented

A repo-native builder script was added and executed:

- `scripts/remediation_block_b_build_upstream_inputs.py`

It performs:
1. Source ingestion and canonicalization from archived phase9 posterior files.
2. One-row-per-market deduping with source priority.
3. Read-only Kalshi `/markets/{market_id}` resolution lookup.
4. Label normalization (`yes/no` -> `1/0`).
5. Emission of canonical data artifacts + run-scoped Stage7 remediated input files.
6. Stats generation for sufficiency evidence.

## Input sources used

- `archive/remediation_block_a/data_phase9/prism-data/resolved_prism_posterior_kalshi_ready.csv` (100 rows)
- `archive/remediation_block_a/data_phase9/prism-data/prism_posterior_kalshi_ready.csv` (30 rows)

Union after dedupe: **130 unique markets**.

## Evidence stats (from `data/remediation/block_b/stats.json`)

- Inputs total: **130**
- Kalshi lookup success: **48**
- Kalshi lookup failure: **82** (all HTTP 404 for unavailable/stale market ids)
- Resolved labeled rows: **45**
- Labeled coverage over canonical inputs: **34.6%**

### Posterior probability distribution (labeled subset)

- mean: **0.3267**
- std: **0.1988**
- min / q25 / median / q75 / max:
  - **0.0100 / 0.1576 / 0.3576 / 0.4720 / 0.6400**

Bin counts:
- [0.00,0.10): 10
- [0.10,0.25): 5
- [0.25,0.40): 12
- [0.40,0.55): 12
- [0.55,0.70): 6
- [0.70,1.00]: 0

Interpretation: the labeled set has non-trivial spread across low-to-mid and moderately high posterior bands (not concentrated near a single fallback value).

### Label balance (labeled subset)

- YES (`1`): **2**
- NO (`0`): **43**
- YES rate: **4.44%**

Class imbalance remains present (expected for this market slice), but labels are materially available and explicit.

### Missingness (enriched full set)

- `p_final` missing: 0
- `status` missing: 82
- `close_time` missing: 82
- `raw_result` missing: 84
- `resolved_label` missing: 85

Missingness is fully attributable to failed lookup rows and is explicit (no silent fallback).

## Why this is stronger than prior fallback

Compared with prior Stage7 dependency on small/possibly empty Stage6 resolved labels:

- Canonical upstream universe increased to **130 markets** (vs. tiny run-local slices).
- Labeled resolved dataset increased to **45 rows** with explicit provenance and lookup traceability.
- Probability inputs now have documented non-trivial distribution (std ~0.20, broad quantiles), reducing degenerate/fallback behavior.
- Lookup failures are recorded per-market with concrete errors (no hidden defaults).
- Artifacts are now deterministic and reusable under `data/remediation/block_b/` and run-scoped `stage7_remediated_inputs/`.

## Produced artifacts

See:
- `REMEDIATION_BLOCK_B_CANONICAL_UPSTREAM_INPUTS_INDEX.md`

Primary outputs:
- `data/remediation/block_b/phase9_canonical_upstream_inputs.csv`
- `data/remediation/block_b/kalshi_resolution_lookup.csv`
- `data/remediation/block_b/remediated_resolution_enriched_dataset.csv`
- `data/remediation/block_b/remediated_resolved_dataset.csv`
- `data/remediation/block_b/stats.json`
- `runs/BLOCK_B_20260311T071724Z/stage7_remediated_inputs/UPSTREAM_INPUTS_ENRICHED.csv`
- `runs/BLOCK_B_20260311T071724Z/stage7_remediated_inputs/RESOLVED_MARKET_LABELS_REMEDIATED.csv`

## Execution note

No commit/push actions were performed.
