# Phase 16 — New Signal Library (Repo-Native, Paper-Only)

## Design rule
All signals are built for **trade-data-first / orderbook-second** architecture.

## Core promoted signal components

### 1) confidence_efficiency_v2
- Formula: `abs(p_final - 0.5) / max(interval_width, epsilon)`
- Role: uncertainty-normalized confidence magnitude.
- Distinctness: not equivalent to raw edge thresholding.

### 2) side_confidence_net_v2
- Formula: `sign(p_final - 0.5) * max(abs(p_final - 0.5) - 0.5*interval_width, 0)`
- Role: directional confidence with uncertainty haircut.
- Distinctness: combines direction + uncertainty in one net statistic.

### 3) ambiguity_overlap_gate_v2
- Formula: overlap of posterior interval with 0.5 midline.
- Role: ambiguity/abstention gate.
- Distinctness: abstention-first reliability filter rather than directional trigger.

### 4) lookup_integrity_gate_v2
- Formula: metadata integrity boolean/probability gate.
- Role: operational quality enforcement.
- Distinctness: orthogonal to predictive edge.

### 5) support_depth_score_v2
- Formula: normalized support depth over `(source_kind, model_version, prob_bucket, width_bucket)`.
- Role: anti-overfit local support guardrail.
- Distinctness: context adequacy control absent in legacy threshold family.

## Secondary (orderbook-second) modifiers
Used only if available and never as sole trigger:
- spread_stability_modifier_v1
- depth_reliability_modifier_v1

If orderbook fields are missing/stale, models continue using trade-data signals only.

## Quarantined signal concept
- synthetic_microstructure_edge_v0
  - Status: QUARANTINE
  - Reason: relies on synthetic spread/depth proxies without validated real-depth feed.

## Acceptance checks
- Must pass friction grid testing (30/50/80/120 bps) as part of strategy package.
- Must demonstrate transfer retention (`OOD/ID >= 0.60`).
- Must preserve $300 feasibility through controlled sizing and support gates.
