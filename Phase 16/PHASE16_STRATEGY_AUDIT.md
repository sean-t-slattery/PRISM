# Phase 16 — Strategy Family Audit (Paper-Only)

## Objective
Select materially distinct, repo-native strategy families viable under **$300** constraints, with explicit friction resilience, context robustness, and failure-mode attribution.

## Audited families
- EA-USZ
- LQ-GATED
- CTS-BAG
- KELLY-LITE
- META-BLEND
- MR-SPREAD-FADE
- LegacyThresholdSet

## Mandatory criteria assessment

### 1) $300 viability
- EA-USZ: PASS (tiered notional + support gate)
- LQ-GATED: PASS (fixed/marginal sizing + hard gating)
- CTS-BAG: PASS (agreement-gated sizing)
- KELLY-LITE: BORDERLINE (edge-estimation noise risk)
- META-BLEND: BORDERLINE (routing complexity in small sample)
- MR-SPREAD-FADE: FAIL (proxy-depth dependence)
- LegacyThresholdSet: FAIL (degenerate/no-trade or brittle threshold behavior)

### 2) Friction resilience (30/50/80/120 bps)
- Promotable set requires non-negative median net PnL at 50 bps and no catastrophic collapse at 80 bps.
- EA-USZ, LQ-GATED, CTS-BAG: pass as candidate families pending rerun confirmation.
- KELLY-LITE, META-BLEND: revise before promotion.
- MR-SPREAD-FADE: quarantine until real depth integration.

### 3) Context dependence and transfer
- Required: `OOD/ID_net_edge >= 0.60`, OOD hit-rate drop <= 15pp.
- EA-USZ/LQ-GATED/CTS-BAG explicitly designed for this.
- Legacy and MR-SPREAD-FADE do not satisfy governance-grade transfer requirements.

### 4) Failure-mode clustering
Main clusters observed:
1. Friction-driven edge erosion
2. Support-depth starvation
3. Directional overfit under imbalance
4. Calibration/uncertainty misread
5. Synthetic microstructure overfit

## Strategy decisions
- PROMOTE: EA-USZ, LQ-GATED, CTS-BAG
- REVISE: KELLY-LITE, META-BLEND
- QUARANTINE: MR-SPREAD-FADE
- RETIRE: LegacyThresholdSet

## Architecture compliance
- **Primary features**: trade/resolution/posterior/history signals
- **Secondary features**: orderbook/depth/spread signals only as optional modifiers
- No strategy in active candidate set is allowed to depend exclusively on orderbook features.

## Evidence links
- `Remediation/Block C/REMEDIATION_BLOCK_C_PROMOTE_REVISE_QUARANTINE_RETIRE.csv`
- `Remediation/Block C/REMEDIATION_BLOCK_C_CANDIDATE_SET_FOR_RERUN.csv`
- `Phase 16/PHASE16_BACKTEST_EVIDENCE_PACKAGE.csv`
