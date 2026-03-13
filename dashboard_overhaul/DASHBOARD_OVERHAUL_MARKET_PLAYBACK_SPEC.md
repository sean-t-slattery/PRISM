# DASHBOARD_OVERHAUL_MARKET_PLAYBACK_SPEC

## Objective
Render market evolution from inception proxy to resolution for each resolved market under test.

## Current canonical source
- `dashboard_overhaul/data/market_playback_points.csv`
- Per-market range files:
  - `market_{market_id}_playback_day.json`
  - `market_{market_id}_playback_week.json`
  - `market_{market_id}_playback_full.json`

## View requirements implemented
- Market-specific selector
- Range toggle: day / week / full
- Overlay leakage boundaries from `leakage_boundaries.json`
- Trade markers from `market_{market_id}_trades.json`

## Known limitation
Playback is currently sparse (signal point + resolution point) because resolved-market full-depth history is missing.
