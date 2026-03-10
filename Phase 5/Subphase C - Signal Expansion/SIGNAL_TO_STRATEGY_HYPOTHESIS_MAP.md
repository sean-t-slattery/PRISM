# SIGNAL_TO_STRATEGY_HYPOTHESIS_MAP

Generated: 2026-03-10 (America/Chicago)
Purpose: Explicit mapping from V2 signals to strategy families and testable hypotheses.

## Hypothesis Matrix

| Hypothesis ID | Signal(s) | Strategy Family | Testable Claim | Expected Benefit | Main Invalidation Trigger |
|---|---|---|---|---|---|
| H001 | S1 | ST1 | Cost-adjusted net edge predicts positive expectancy vs naive threshold baseline | Higher precision entries | Posterior miscalibration by category |
| H002 | S2 | ST1 | Conviction weighting improves risk-adjusted return at slight trade-count cost | Better Sharpe-like profile | Confidence proxy not informative |
| H003 | S3 | ST2 | Imbalance pressure improves continuation entries in active markets | Better short-horizon hit rate | Thin-book noise dominates |
| H004 | S4 | ST2 | Spread compression + impulse identifies breakouts better than momentum-only entry | Earlier but safer breakouts | False breakout clusters |
| H005 | S5 | ST2/ST6 | Liquidity vacuum detection reduces adverse fills and tail drawdowns | Better downside control | Vacuum proxy is too noisy |
| H006 | S6 | ST3/ST7 | Intra-category relative edge ranking outperforms absolute edge ranking | Better cross-sectional allocation | Category sample too small/unstable |
| H007 | S7 | ST3 | Linked-market consistency gaps mean-revert enough to monetize after costs | Market-neutral alpha sleeve | Persistent structural divergence |
| H008 | S8 | ST4 | Extreme disagreement is a reliability warning and should downweight exposure | Lower left-tail outcomes | Missed true dislocations |
| H009 | S9 | ST4/ST7/ST8 | Multi-family consensus improves stability vs any single-family trigger | Reduced variance of returns | Correlated model errors |
| H010 | S12 | ST4/ST5/ST8 | Regime-conditional gating improves robustness across category and lifecycle states | Improved worst-case performance | Regime misclassification |
| H011 | S10 | ST5 | Relative update velocity helps timing near event-information bursts | Better timing around updates | Timestamp/latency artifacts |
| H012 | S11 | ST2 | Edge acceleration improves switch logic between breakout and mean reversion | Reduced whipsaw | High-frequency noise overfit |

## Coverage Check Against Requirements
- **Market-structure included:** H003/H004/H005 (S3/S4/S5).
- **Cross-family/disagreement/relative-value included:** H006/H007/H008/H009.
- **Category/regime-conditional included:** H010 (plus S6 category conditioning).

## Minimal Evaluation Plan (for next phase)
1. Start with P1 hypotheses: H001, H003, H005, H006, H009, H010.
2. Evaluate on resolved-only scoring first; keep live track as monitoring-only.
3. Require per-category and per-time-to-settlement slices to verify non-spurious edge concentration.
4. Promote P2/P3 hypotheses only if P1 shows stable effect after cost/slippage assumptions.
