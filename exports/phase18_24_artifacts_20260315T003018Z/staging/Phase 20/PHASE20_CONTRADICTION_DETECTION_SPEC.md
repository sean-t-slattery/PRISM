# PHASE20_CONTRADICTION_DETECTION_SPEC

## Monitor
- `M005 contradiction_rate`
- Metric: `contradiction_count`

## Definition (initial conservative)
A contradiction is counted when two critical inputs in the same cycle imply opposing intervention direction (e.g., one requests continue while another requests hard stop) without an adjudication override.

## Thresholds
- WARN: `>1`
- ALERT: `>2`
- SAFE_STOP: `>3`

## Required Actions
- At ALERT: raise incident and annotate contradictory pairs.
- At SAFE_STOP: enforce stop and manual adjudication before restart.

## Evidence
Include contradiction IDs or pair keys in monitor evidence payload.
