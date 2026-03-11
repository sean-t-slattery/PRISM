# Remediation Block C — New Signal Library

These are materially distinct from legacy `p_final`/edge-only families.

## new_confidence_efficiency
- Definition: abs(p_final - 0.5) / max(interval_width, eps)
- Information-content intent: capture uncertainty structure and operational reliability, not just posterior direction.
- Expected failure mode: can underperform when posterior intervals are miscalibrated or data quality labels are stale.

## new_center_overlap
- Definition: amount of posterior interval crossing 0.5
- Information-content intent: capture uncertainty structure and operational reliability, not just posterior direction.
- Expected failure mode: can underperform when posterior intervals are miscalibrated or data quality labels are stale.

## new_side_confidence
- Definition: distance from 0.5 net of half-interval uncertainty
- Information-content intent: capture uncertainty structure and operational reliability, not just posterior direction.
- Expected failure mode: can underperform when posterior intervals are miscalibrated or data quality labels are stale.

## new_lookup_integrity
- Definition: lookup_ok as operational reliability signal
- Information-content intent: capture uncertainty structure and operational reliability, not just posterior direction.
- Expected failure mode: can underperform when posterior intervals are miscalibrated or data quality labels are stale.

