# PHASE20_DRIFT_DETECTION_SPEC

## Monitor
- `M004 posterior_drift`
- Metric: `drift_zscore`
- Source: diagnostics snapshots (`runs/*/live_kalshi/markets/*/diagnostics.json`) or fixture payloads.

## Thresholds
- WARN: `drift_zscore > 2.0`
- ALERT: `drift_zscore > 3.0`
- SAFE_STOP: `drift_zscore > 4.0`

## Interpretation
- Drift is treated as distribution instability risk, not guaranteed model failure.
- Persistent ALERT/SAFE_STOP suppresses normal strategy recommendations.

## Evidence Fields
- current value
- threshold crossed
- source timestamp
- source file/path

## Fail-safe
If drift cannot be computed but other critical data indicates instability, global severity may still escalate via policy aggregation.
