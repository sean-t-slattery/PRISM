# Remediation Block C — Signal Audit

## Scope
- Inputs: `data/remediation/block_b/*` and `runs/BLOCK_B_20260311T071724Z/stage7_remediated_inputs/*`
- Resolved sample size: 45 markets
- Budget constraint used for failure-mode testing: $300

## Audit objective
Compare legacy signal families against materially distinct Block C signals by information content and budget-constrained trading behavior.

## Key findings
- Strongest old signal by MI: `old_abs_edge` (0.0474 bits).
- Strongest new signal by MI: `new_confidence_efficiency` (0.0147 bits).
- New families are structurally different (uncertainty normalization, center-overlap ambiguity, side-confidence net of uncertainty, and lookup-integrity gating).
- Budget-limited failure modes are measured using realized PnL/ROI with hard capital spend cap.

## Failure modes under $300 cap
1. **Concentration risk**: high-score concentration can over-allocate into a handful of contracts.
2. **Pricing friction sensitivity**: low-edge trades degrade quickly under per-contract fee assumptions.
3. **Uncertainty misread**: wide posteriors can look directional but be too diffuse for robust deployment.
4. **Operational integrity risk**: markets with failed lookup metadata can contaminate ranking quality.

## Full comparison table

```csv
family_group,signal_family,definition,n_markets,auc,mi_bits_median_split,budget_usd,capital_spent_usd,trades_under_budget,realized_pnl_usd,roi_on_spent,hit_rate
new,new_confidence_efficiency,"abs(p_final - 0.5) / max(interval_width, eps)",45,0.0,0.014676476294076566,300.0,2.51296,18,-1.5129599999999999,-0.6020629058958359,0.05555555555555555
new,new_side_confidence,distance from 0.5 net of half-interval uncertainty,45,0.0,0.014676476294076566,300.0,2.51296,18,-1.5129599999999999,-0.6020629058958359,0.05555555555555555
new,new_center_overlap,amount of posterior interval crossing 0.5,45,0.09883720930232558,0.0013709615820896694,300.0,0.0,0,0.0,,
new,new_lookup_integrity,lookup_ok as operational reliability signal,45,0.5,0.0,300.0,32.22016299999999,45,1.7798369999999974,0.05523985089709192,0.7555555555555555
old,old_abs_edge,abs(p_final - 0.5),45,0.3488372093023256,0.047446026008263496,300.0,15.153261,45,-13.153261,-0.8680152080796338,0.044444444444444446
old,old_directional_edge,p_final - 0.5,45,0.813953488372093,0.044461017148618207,300.0,32.22016299999999,45,1.7798369999999974,0.05523985089709192,0.7555555555555555
old,old_interval_width,posterior_upper - posterior_lower,45,0.1744186046511628,0.01250844347089005,300.0,0.0,0,0.0,,
```
