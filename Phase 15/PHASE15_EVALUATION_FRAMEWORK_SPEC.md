# PHASE15 Evaluation Framework Spec

1. Build canonical universe from adjudicated inputs only.
2. Preserve leakage-safe ordering by chronological `close_time`.
3. Within permitted post-leakage region, split to train/validation/test and evaluate historical-vs-forward behavior via time segments.
4. Evaluate across buckets: aligned vs non-aligned, YES vs NO, fee/slippage, $300 viability, replay dependence, family concentration, price buckets.
5. Block trust if criteria are unbalanced or fallback-dependent.
