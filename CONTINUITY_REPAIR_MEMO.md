# CONTINUITY_REPAIR_MEMO

## What was repaired
1. Classified every orphan simulation ID into required buckets.
2. Applied deterministic canonical repair only where a unique optimization sibling existed (6 IDs).
3. Enforced gate-safe purge: all orphan simulation rows (including repaired aliases) excluded from gate-facing evidence aggregation.
4. Recomputed simulation summary metrics immediately on linked-only valid set.

## Classification policy
- **recoverably_mappable**: orphan stem matched exactly one optimization sibling (`*_pcX`) and therefore had deterministic canonical target.
- **invalid_extra_output**: no optimization sibling exists; cannot produce canonical linkage.
- **ambiguous_exclude**: >1 possible optimization sibling (none observed in this pass).

## Result
- Orphans identified: 50
- Repaired links: 6
- Gate-facing orphan usage: disallowed and set to FALSE
- Continuity blocker status: still blocked due global tested→full-chain gap
