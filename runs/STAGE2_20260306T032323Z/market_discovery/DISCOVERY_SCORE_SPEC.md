# DISCOVERY_SCORE_SPEC (KALSHI_MARKET_DISCOVERY_AND_SELECTION)

Run ID: STAGE2_20260306T032323Z

## Endpoint

- base_url: from KALSHI_BASE_URL (default: https://api.elections.kalshi.com/trade-api/v2)
- path: /markets (default /markets)

## Filtering

- status: open/active
- min_hours_to_close: 48.0
- max_spread: 0.25
- volume_threshold_requested: 500.0
- volume_threshold_used: 0.0

Notes:
- Prices are normalized to probability scale in [0,1] if provided in cents.
- Volume may fall back to open_interest if volume fields are zero/missing.

## Scoring

PRISM_RESEARCH_SCORE = 0.30*liquidity_score + 0.25*spread_score + 0.25*volume_score + 0.10*time_to_expiry_score + 0.10*price_variability_score

Each component is scaled to approximately [0,1] with saturating transforms.

## Selection

- policy: top_k_overall
- k: 10
- multivariate/cross-category markets are allowed and may appear in the top-k based on score.
