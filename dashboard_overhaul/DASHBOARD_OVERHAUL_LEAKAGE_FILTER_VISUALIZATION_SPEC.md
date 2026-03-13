# DASHBOARD_OVERHAUL_LEAKAGE_FILTER_VISUALIZATION_SPEC

## Goal
Make leakage filtering explicit on every market playback view.

## Canonical source
- `dashboard_overhaul/data/leakage_windows.csv`
- `dashboard_overhaul/data/leakage_boundaries.json`

## Current encoding
- `filter_name`
- `start_time`
- `end_time`
- `source`
- `is_explicit`

## Visualization contract
- Render amber vertical band over the affected time interval.
- Tooltip text must state filter name, source, and whether boundary is explicit or inferred.
- If no explicit interval exists, dashboard must display `Leakage boundary unavailable` instead of pretending no filter exists.

## Linkage
Leakage bands must share the same x-axis as playback price and trade markers.
