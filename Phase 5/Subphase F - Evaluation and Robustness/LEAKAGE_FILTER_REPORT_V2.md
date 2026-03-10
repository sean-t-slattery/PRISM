# LEAKAGE_FILTER_REPORT_V2

Generated: 2026-03-10 (America/Chicago)
Source chain: `OPT_TO_SIM_ID_MAP_V2.csv`, `SIMULATION_COVERAGE_REPORT_V2.csv`

## C2 refresh (resolved-first expanded + WS3-linked chain)

- Input strategies tested: **966**
- Leakage removed: **546**
- Survivors after leakage: **420**
- Survivor ratio: **43.48%** (420/966)

Finite-sample binding check (Wilson 95% CI):
- Survivor ratio CI: **[40.38%, 46.62%]**

Policy interpretation vs Phase 5 V2 C2 band:
- Even CI upper bound is below typical GREEN/AMBER survivor thresholds used in Phase 5 gate policy.
- **C2 status: RED (hard fail).**

## Support-floor submetrics (n>=10, n>=20)
Could not be freshly recomputed from available V2 artifacts because the per-strategy support-depth table used to derive `survivors_n_ge_10` and `survivors_n_ge_20` is not present in the WS4 workspace snapshot.

Exact missing dependency:
- **WS3 strategy support-depth export** keyed by `strategy_spec_id` with per-strategy effective sample count (`n_eff` or equivalent), post-leakage.

## Linked-only evidence compliance
- Gate-facing chain excludes orphan simulations: **TRUE** (`gate_facing_uses_orphan_sims=FALSE`).
- This report uses only linked/evaluable continuity artifacts.
