# DASHBOARD_OVERHAUL_PANEL_SPEC

## Strategy Overview
- Source: `/api/strategy-registry`, `/api/strategy-summaries`
- Scope: operable strategies only
- Freshness: current page load time
- Decision question: which strategy is active and what does it do?

## Markets
- Source: `/api/markets`
- Scope: resolved markets under test
- Decision question: which market do I want to inspect?

## Market Playback
- Source: `/api/market/{market_id}/playback`, `/api/market/{market_id}/trades`, `/api/leakage-boundaries`
- Decision question: how did this market evolve and where were trades/leakage filters?

## Cumulative PnL
- Source: `/api/pnl/cumulative`
- Decision question: what moved desk PnL over time?

## Per-Strategy PnL
- Source: `/api/pnl/cumulative` (grouped client-side for current implementation)
- Decision question: which strategy contributed to current pnl?
