# REMEDIATION BLOCK C — New Strategy Library (Paper-Only, Repo-Native Spec)

## Data basis
Primary dataset: `data/remediation/block_b/remediated_resolved_dataset.csv` (45 resolved rows).

Key usable fields now:
- `p_final`, `posterior_lower`, `posterior_upper`
- `resolved_label`
- `source_kind`, `model_version`, `timestamp`, `close_time`

Derived fields required for all families:
- `uncertainty_width = posterior_upper - posterior_lower`
- `edge_centered = p_final - 0.5`
- `z_edge = edge_centered / max(uncertainty_width, epsilon)`
- context buckets: `prob_bucket`, `width_bucket`, `source_kind`, `model_version`

---

## Family 1 — EA-USZ (Edge-Adjusted Uncertainty-Scaled Z)

### Why distinct
Not a raw threshold on `p_final`; it acts on uncertainty-normalized signal magnitude and sign.

### Signal
- `z_edge = (p_final - 0.5) / max(uncertainty_width, 0.02)`
- enter YES if `z_edge >= z_hi`
- enter NO if `z_edge <= -z_hi`
- HOLD otherwise

### Risk and economics
- map |z_edge| to notional tier: $7.5 / $15 / $22.5 capped by Block B rules
- reject if predicted gross edge <= friction scenario

### Support/depth checks
- require context support N>=12 in matching `(source_kind, width_bucket, prob_bucket)`

### Transfer checks
- evaluate in held-out context folds by `source_kind+model_version`

### Candidate grid
- `z_hi ∈ {0.6, 0.9, 1.2}`
- width floor `epsilon ∈ {0.02, 0.04}`

---

## Family 2 — LQ-GATED (Liquidity/Quality Gated Directional)

### Why distinct
Decision is two-stage: quality and support gating first, then direction. Trades can be blocked even with directional edge.

### Signal
- base direction from `edge_centered`
- trade only if all gates pass:
  1. uncertainty gate: `uncertainty_width <= w_max`
  2. support gate: local context N >= 12
  3. friction-adjusted edge gate: expected net edge bps > 0

### Risk/economics
- fixed $15 in soft confidence regime, $7.5 in marginal regime
- stress mode shrinks concurrency from 4 to 2

### Candidate grid
- `w_max ∈ {0.18, 0.24, 0.30}`
- min expected net edge bps ∈ {5, 15, 25}

---

## Family 3 — CTS-BAG (Context-Transfer-Stable Bagged Signals)

### Why distinct
Not single-rule thresholding: ensemble over context-specialist weak learners with transfer penalty.

### Signal
- train weak signal heads per context bucket:
  - head A: probability bucket specialist
  - head B: uncertainty bucket specialist
  - head C: source/model specialist
- combine via weighted vote where weights penalize heads with poor OOD fold performance.

### Transfer objective
maximize ID net edge subject to OOD retention ratio >= 0.60.

### Risk/economics
- size scales with ensemble agreement score (low agreement -> HOLD)

### Candidate grid
- minimum agreement score ∈ {0.55, 0.65, 0.75}
- OOD penalty lambda ∈ {0.5, 1.0, 2.0}

---

## Family 4 — KELLY-LITE (Constrained Fractional Sizing)

### Why distinct
Primary novelty is dynamic size by confidence/edge, not entry thresholding.

### Signal/sizing
- derive edge estimate `e = |p_final - 0.5| - friction_buffer`
- tentative fraction `f = clamp(alpha*e, 0, f_max)`
- target notional = `f * deployable_capital`
- clip to Block B min/max notional and integer-share feasibility

### Controls
- drawdown-aware throttling from Block B (`loss_streak_throttle`, daily/weekly stops)
- force HOLD on low-support contexts

### Candidate grid
- `alpha ∈ {0.8, 1.2, 1.6}`
- `f_max ∈ {0.08, 0.12, 0.16}`

---

## Family 5 — META-BLEND (Regime Switch Meta-Selector)

### Why distinct
Meta-policy that routes each decision to one of EA-USZ / LQ-GATED / CTS-BAG based on context reliability score.

### Router
- reliability score from:
  - support depth percentile
  - width regime stability
  - recent OOD degradation score
- choose child family with highest expected net edge under active friction scenario

### Candidate grid
- switch threshold ∈ {0.55, 0.65, 0.75}
- min child confidence ∈ {0.50, 0.60}

---

## Family 6 — MR-SPREAD-FADE (Mean-Reversion w/ Synthetic Spread Proxy)

### Why distinct
Contrarian directional logic tied to synthetic spread stress.

### Current status
Quarantine candidate only. Needs real quote depth integration to avoid synthetic-overfit risk.

---

## Family 7 — Legacy Threshold Set (Retire)

### Members
- `threshold_dir_0.02`
- `threshold_dir_0.05`
- `threshold_dir_0.10`
- `threshold_dir_0.15`

### Retirement reason
Empirically degenerate under current repaired inputs (zero-trade outcomes) and lacks required friction/support/transfer governance.

---

## Common failure-mode checklist (all families)

1. **Low context support** -> false confidence / unstable edge
2. **Imbalance exploitation** -> persistent NO bias masquerading as alpha
3. **Friction underestimation** -> positive gross edge but negative net
4. **Transfer collapse** -> ID performance not portable to held-out contexts
5. **Sizing instability** -> overreaction near uncertainty floor

Each family report must include these failures explicitly with reason-coded counts.

---

## Minimum auditable acceptance package per family

- strategy spec hash and parameter grid
- per-trade audit CSV with support + transfer fields
- friction sensitivity table (30/50/80/120 bps)
- ID/OOD split metrics and degradation ratios
- failure-mode counts by reason code

Only families passing this package are eligible for promotion.