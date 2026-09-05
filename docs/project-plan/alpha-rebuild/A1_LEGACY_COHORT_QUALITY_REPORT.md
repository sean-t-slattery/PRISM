# A1.2 — Reproducible legacy-cohort quality report

**Candidate:** `data/remediation/block_b/remediated_resolved_dataset.csv`
**Content SHA-256:** `119580cce74516994b4ca014ea20c02b4be711cf19e1d17f6e0f37c7c9f2a9a7`
**Result:** `NOT_ELIGIBLE` — no strategy tuning or backtest promotion may use
this file as a point-in-time cohort.

The machine-readable result is
[A1_LEGACY_CANDIDATE_QUALITY_AUDIT.json](A1_LEGACY_CANDIDATE_QUALITY_AUDIT.json).
It is reproduced by:

```bash
python3 scripts/alpha_rebuild/audit_a1_legacy_candidate.py \
  --candidate data/remediation/block_b/remediated_resolved_dataset.csv \
  --out /tmp/a1_legacy_candidate_quality.json
```

## Observed coverage

| Measure | Result |
|---|---:|
| Rows | 45 |
| Rows with legacy `timestamp` | 45 |
| Rows with a nonempty resolution-like field | 45 |
| Rows with arrival timestamp | 0 |
| Rows with executable bid/ask/depth fields | 0 |
| Canonical event identifiers / payload hashes / sequence | 0 rows / absent columns |
| Required component artifacts | 0 of 4 present |

## Failing conditions

1. The file stores final posterior values and resolution results, not a raw
   event/quote ledger.
2. It has no arrival timestamps, so an as-of information set cannot be
   reconstructed.
3. It has no executable bid/ask/depth observations, so it cannot support the
   mandatory price baseline or cost-aware replay.
4. It lacks record IDs, source sequences, raw-payload hashes, schema version,
   and immutable partition manifests.
5. The 45 labeled rows are not enough to cure those lineage gaps, and the
   legacy source reports broader upstream lookup failures. Labels alone are
   never alpha evidence.

## Disposition

The input remains a preserved **historical context** artifact. It may inform
the data-steward's coverage plan, but it cannot become training, tuning,
calibration, replay, or holdout data by relabeling it. A1 stays `NOT STARTED`
at the epoch level until an eligible canonical cohort and independent
quality review exist.
