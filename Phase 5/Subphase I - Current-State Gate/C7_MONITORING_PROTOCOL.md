# C7 Monitoring Protocol
Timestamp: 2026-03-10 19:13 CDT

C7 remains **YELLOW** due to taxonomy transfer uncertainty.

## Monitoring triggers
1. Taxonomy contradiction count > 0 across whitelist rows.
2. Any whitelist family with proxy-only classification share > 20% week-over-week.
3. Out-of-whitelist placement attempt detected.
4. Regime drift causing non-NBA proxy dependence > 10% in live candidate queue.

## Downgrade conditions
- Immediate HOLD if contradiction_count > 3 in any run.
- Downgrade terminal decision to HOLD_SCOPE_REPAIR if whitelist violation occurs.
- Revert to C7 RED if taxonomy confidence evidence is stale >14 days.

## Upgrade evidence required (for C7 GREEN)
- First-class taxonomy mapping for whitelist families (not title-proxy inferred).
- Two consecutive cycles with contradiction_count = 0 and stable category attribution.
- Independent validation memo proving transfer consistency from resolved to live placement slice.
