# C2 Denominator Audit
Timestamp: 2026-03-10 19:13 CDT

## Decision
**C2 Result: GREEN_SCOPE_LIMITED**

Rationale: support is robust inside the authoritative gate universe (150/150), but broad-stack survivorship from research universe is materially pruned and cannot support a global robustness claim.

## Denominator accounting
| Universe | Total | Retained | Survivor Ratio | Leakage Exclusions | Support Exclusions | Other Exclusions | Notes |
|---|---:|---:|---:|---:|---:|---:|---|
| Broad research | 966 | 420 | 0.4348 | 546 | 0 | 0 | Pre-authoritative filtering stage |
| Post-filter candidate | 420 | 150 | 0.3571 | 0 | 220 | 50 | 50 = unsupported/orphan linkage exclusions |
| Authoritative placement | 150 | 150 | 1.0000 | 0 | 0 | 0 | Gate-facing whitelist scope |

### Exclusion reasons (explicit)
- Leakage exclusion (546): contamination risk relative to gate policy.
- Support exclusion (220): insufficient viability for optimization→simulation→placement chain.
- Unsupported exclusion (44): invalid simulation ID artifacts.
- Recoverable alias exclusion (6): mappable but excluded to avoid alias double-counting in gate metrics.

## Interpretation guardrail
C2 is **not** a claim that the research universe is broadly stable. It is a claim that, after hard pruning, the authoritative placement slice is support-clean.
