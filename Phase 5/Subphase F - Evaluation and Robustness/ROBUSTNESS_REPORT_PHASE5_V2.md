# ROBUSTNESS_REPORT_PHASE5_V2

Generated: 2026-03-10 (America/Chicago)
Evidence policy: linked-only valid simulation chain (no orphan sim usage).

## Refresh status by criterion (requested: C2/C3/C4/C6/C7)

- **C2 (Leakage/Support): REFRESHED**
  - 420 / 966 survivors (43.48%), Wilson 95% CI [40.38%, 46.62%]
  - Status: **RED hard fail**

- **C3 (Signal Breadth): NOT FULLY REFRESHABLE**
  - Missing dependency: **WS3 optimization leaderboard with objective score + bucket labels** required for `top_decile_bucket_count`, `max_bucket_share`, `bucket_degradation_pct`.

- **C4 (Robustness Quality): NOT FULLY REFRESHABLE**
  - Missing dependency: **WS3 robustness classification table keyed by optimization_id** (ROBUST/BORDERLINE/UNREALISTIC) required for shortlist robustness ratios.

- **C6 (Simulation Risk/Return): REFRESHED (linked-only)**
  - rows: 150 linked-only
  - median ROI: 0.0277
  - p10 ROI: 0.0185
  - mean ROI: 0.069416
  - positive rate: 100% (Wilson lower 95% bound: 97.50%)
  - Status: **PASS on available point evidence**

- **C7 (Transferability/Coverage): REFRESHED**
  - families=6, categories=2, thin-support cell count=1, unknown-category rows=79
  - Status: **FAIL / soft blocker**

## Continuity and gate-facing validity
- Raw simulated IDs: 200
- Linked gate-eligible IDs: 150
- Orphan IDs excluded from gate metrics: 50
- `gate_facing_uses_orphan_sims = FALSE` (compliant)

## Net Phase-5 robustness posture (V2 refresh pass)
- Hard blocker persists via C2 RED.
- C7 still blocks approval on transferability quality.
- C3/C4 remain unresolved pending explicit WS3 dependencies above.
- Therefore: **no upgrade to trade-approval state from this refresh pass**.
