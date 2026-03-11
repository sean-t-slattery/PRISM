# C2 Stress Test Report
Timestamp: 2026-03-10 19:13 CDT

Stress framing applied across three denominator definitions:

1. **Broad stress** (N=966): fails broad survivorship expectations due to heavy leakage/support pruning.
2. **Candidate stress** (N=420): moderate fragility; 35.71% retained to authoritative.
3. **Authoritative stress** (N=150): stable under hard-policy filters; survivor ratio 1.00.

## Stress outcomes
- If leakage policy is relaxed: rejected by governance (would reintroduce contaminated rows).
- If orphan inclusion is relaxed: rejected by continuity integrity policy.
- If support floor is relaxed: rejected by deployment reliability policy.

## Final stress conclusion
C2 is deployable **only inside authoritative placement scope** and should be monitored for denominator drift. Any fall in authoritative survivor ratio below 0.90 or increase in unsupported rows >5 triggers downgrade review.
