# PHASE5_VISUAL_DIAGNOSTICS_SPEC.md

## Purpose
Define required visual diagnostics for Phase 5 gate criteria C1–C8 and enforce criterion-linked evidence standards.

## Required Diagnostic Set (V1–V8)

### V1. Leakage Funnel + Support Histogram (C2)
**Must show**
- Input -> excluded (by code) -> survivors
- `n` distribution among survivors
- Vertical threshold lines at n=10 and n=20

**Required annotations**
- Survivor ratio
- `% survivors n<10`
- `% survivors n<20`

### V2. Support ECDF (C2)
**Must show**
- ECDF of `n` for all survivors
- Markers for target support thresholds

**Required annotations**
- `P(n>=10)` and `P(n>=20)`

### V3. Generalization / Concentration Panel (C3)
**Must show**
- Strategy performance by `volume_min`, `uncertainty_max`, and `edge_threshold`
- Bucket share of shortlisted IDs

**Required annotations**
- Dominant bucket share
- Best-to-next-bucket degradation
- Top-decile bucket count

### V4. Robustness Heatmap (C4)
**Must show**
- Optimization grid cells colored by robustness class
- Overlay of shortlisted IDs on grid

**Required annotations**
- shortlist robust %
- shortlist borderline %
- shortlist unrealistic count

### V5. Optimization→Simulation Continuity Map (C5)
**Must show**
- Sankey or bipartite mapping: optimization IDs -> simulation IDs
- Explicit orphan simulation IDs

**Required annotations**
- coverage % linked
- orphan count
- one-to-one mapping violations

### V6. Simulation Risk-Return Distribution (C6)
**Must show**
- ROI distribution (hist/violin)
- tail metrics panel (P10/P50/P90)
- drawdown summary and exposure concentration

**Required annotations**
- median ROI
- p10 ROI
- max drawdown
- positive rate

### V7. Transferability Coverage Map (C7)
**Must show**
- category/regime coverage matrix for resolved and live slices
- consistency markers for shared dimensions

**Required annotations**
- unresolved contradiction count
- minimum-support failures by category/regime

### V8. Gate Outcome Dashboard (C1–C8)
**Must show**
- PASS/FAIL state per criterion
- HARD vs SOFT markers
- final terminal decision implied by logic

**Required annotations**
- triggered hard fails
- shortlist eligibility status
- final decision text

---

## Criterion-to-Visual Mapping (mandatory)
| Criterion | Required visuals |
|---|---|
| C1 Label Integrity | V8 (+ optional integrity panel) |
| C2 Leakage/Support | V1, V2, V8 |
| C3 Signal Breadth | V3, V8 |
| C4 Robustness | V4, V8 |
| C5 Continuity | V5, V8 |
| C6 Sim Risk-Return | V6, V8 |
| C7 Transferability | V7, V8 |
| C8 Documentation | V8 + completed template checklist |

---

## Visual Acceptance Rules
A gate packet is incomplete unless:
1. All required visuals for each failed/passed criterion are present.
2. Every visual includes threshold lines/annotations tied to gate criteria.
3. Every visual states source artifact(s), generation timestamp, and data slice scope.
4. Any missing visual forces C8 failure (documentation incompleteness).

---

## Naming Convention
- `P5_V1_leakage_funnel.png`
- `P5_V2_support_ecdf.png`
- `P5_V3_concentration_panel.png`
- `P5_V4_robustness_heatmap.png`
- `P5_V5_opt_sim_continuity.png`
- `P5_V6_sim_risk_return.png`
- `P5_V7_transferability_map.png`
- `P5_V8_gate_dashboard.png`

## Metadata sidecar (per figure)
Each figure should have a sidecar JSON with:
- `figure_id`
- `criteria`
- `source_artifacts`
- `filters_applied`
- `timestamp`
- `owner`
- `key_values`

This enables auditable criterion-level evidence reconstruction.