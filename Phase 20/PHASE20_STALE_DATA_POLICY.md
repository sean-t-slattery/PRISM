# PHASE20_STALE_DATA_POLICY

## Monitor
- `M001 data_staleness`
- Metric: `feed_age_seconds`

## Thresholds
- WARN: `>30s`
- ALERT: `>60s`
- SAFE_STOP: `>180s`

## Handling
- WARN: continue in degraded cadence.
- ALERT: suppress high-frequency recommendations and require operator visibility.
- SAFE_STOP: block recommendation emission until freshness recovers below alert threshold and operator reset is completed.

## Fail-safe
If freshness timestamp is missing/unparseable for critical feeds, classify as SAFE_STOP.
