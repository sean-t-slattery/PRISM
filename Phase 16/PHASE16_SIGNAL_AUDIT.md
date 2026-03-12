# Phase 16 — Signal Family Audit (Paper-Only)

## Scope and binding constraints
- Governing spec: `Governance/PHASE16_GOVERNANCE_SPEC.md`
- Architecture rule enforced: **trade-data-first, orderbook-second**
- Capital regime: **$300 max bankroll**, small-cap viability required
- Data basis:
  - `Remediation/Block C/REMEDIATION_BLOCK_C_OLD_VS_NEW_COMPARISON.csv`
  - `Phase 16/PHASE16_BACKTEST_EVIDENCE_PACKAGE.csv`
  - `Phase 16/PHASE16_MARKET_EXPANSION_SCORING_TABLE.csv`

## Family-level audit dimensions
Each signal family was reviewed for:
1. Information content
2. Replay dependence
3. Forward stability
4. YES/NO asymmetry
5. Market concentration
6. Fee/slippage sensitivity
7. Transfer behavior

## Legacy signal families (baseline)

### old_abs_edge
- Information content: highest median-split MI in baseline set (`0.0474` bits) but economically brittle.
- Replay dependence: high (single-axis posterior-distance replay behavior).
- Forward stability: weak under friction; realized PnL negative in Block C evidence package.
- YES/NO asymmetry: drifts toward NO-heavy behavior under class imbalance.
- Concentration: moderate-to-high, no explicit context gate.
- Fee/slippage sensitivity: high; net expectancy collapses quickly.
- Transfer behavior: no explicit OOD gate in legacy pathway.
- Status implication: not promotable as active family.

### old_directional_edge
- Information content: high AUC but fragile to thresholding policy.
- Replay dependence: high (direction-only threshold mechanics).
- Forward stability: better than `old_abs_edge` but still lacks context/transfer controls.
- YES/NO asymmetry: directional bias sensitive to prior drift.
- Concentration: moderate.
- Fee/slippage sensitivity: medium-high.
- Transfer behavior: ungoverned; no OOD retention rule.
- Status implication: historical comparator only.

### old_interval_width
- Information content: low actionability as standalone entry signal.
- Replay dependence: medium.
- Forward stability: poor as a direct alpha source.
- YES/NO asymmetry: neutral.
- Concentration: low.
- Fee/slippage sensitivity: N/A due to low entry frequency.
- Transfer behavior: not evaluated as a standalone strategy basis.
- Status implication: retain only as feature component.

## New signal families (repo-native, materially distinct)

### new_confidence_efficiency
- Definition: `abs(p_final - 0.5) / max(interval_width, eps)`
- Information content: modest, but adds uncertainty normalization absent in legacy.
- Replay dependence: medium (depends on posterior calibration quality).
- Forward stability: weak in current evidence; negative ROI under tested settings.
- YES/NO asymmetry: can bias when intervals are systematically skewed.
- Concentration: low-to-moderate.
- Fee/slippage sensitivity: high due to modest edge magnitude.
- Transfer behavior: requires explicit fold-based OOD enforcement.
- Failure class: calibration-driven + sample-support-driven.

### new_center_overlap
- Definition: interval mass overlapping 0.5
- Information content: low as direct trade trigger; useful as ambiguity detector.
- Replay dependence: medium.
- Forward stability: good as a filter, not as primary signal.
- YES/NO asymmetry: low.
- Concentration: low.
- Fee/slippage sensitivity: low (usually suppresses trading).
- Transfer behavior: robust as abstention feature.
- Failure class: undertrading/opportunity-cost.

### new_side_confidence
- Definition: side confidence net of half-width uncertainty
- Information content: similar to confidence-efficiency, but side-aware.
- Replay dependence: medium.
- Forward stability: currently weak; negative ROI in evidence package.
- YES/NO asymmetry: medium (depends on label balance and cutoff policy).
- Concentration: low-to-moderate.
- Fee/slippage sensitivity: high.
- Transfer behavior: requires strict context fold checks.
- Failure class: directional + friction-driven.

### new_lookup_integrity
- Definition: `lookup_ok` operational reliability feature
- Information content: near-zero MI alone, but strong governance value.
- Replay dependence: low.
- Forward stability: high as a risk gate.
- YES/NO asymmetry: low.
- Concentration: low.
- Fee/slippage sensitivity: indirect.
- Transfer behavior: positive (portably filters bad metadata contexts).
- Failure class: data-quality gating tradeoff (coverage vs reliability).

## Audit conclusions
1. No single new signal is sufficient as standalone alpha under current friction.
2. **Signal ensembles with support/transfer gates are mandatory** for $300 viability.
3. `new_lookup_integrity` should remain a hard gate in all active stacks.
4. Legacy raw-threshold signal use is retired from active promotion pathways.
5. Trade-data-first remains primary; orderbook-derived fields are secondary modifiers only when available and non-blocking.

## Classification summary (signal-family level)
- PROMOTE: uncertainty-scaled + context-gated composites (implemented via strategy families)
- REVISE: confidence-only standalone triggers
- QUARANTINE: spread/depth-proxy-only microstructure proxies without validated depth feed
- RETIRE: pure threshold-only posterior-direction families as active production candidates
