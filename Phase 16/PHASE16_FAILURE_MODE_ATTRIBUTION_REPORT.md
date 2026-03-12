# Phase 16 — Failure Mode Attribution Report

## Attribution schema
Every candidate must classify outcomes into one or more dominant causes:
1. Directional edge-driven
2. Sample/support-driven
3. Liquidity/friction-driven
4. Calibration/uncertainty-driven
5. Execution/sizing-driven
6. Metadata/integrity-driven

## Why wins / why loses (family-level)

### EA-USZ
- Wins: uncertainty-normalized edge avoids weak-confidence entries.
- Loses: aggressive z-floor settings can overtrade noisy edge pockets.
- Loss cluster: friction-driven in mid-confidence bins.
- Edge type: directional + sample moderated.

### LQ-GATED
- Wins: quality/support gates suppress low-quality entries.
- Loses: gate starvation during fast regime transitions.
- Loss cluster: sample/support-driven missed-opportunity zones.
- Edge type: directional conditioned on support quality.

### CTS-BAG
- Wins: transfer-aware specialist weighting improves portability.
- Loses: unstable specialist weights in very low-support contexts.
- Loss cluster: sample-driven + transfer-shift clusters.
- Edge type: directional blended with transfer stability.

### KELLY-LITE
- Wins: improves capital efficiency when edge estimates are stable.
- Loses: noisy edge estimates induce oversizing.
- Loss cluster: execution/sizing-driven drawdown bursts.
- Edge type: directional with sizing amplification risk.

### META-BLEND
- Wins: adaptive routing can outperform single-family policies.
- Loses: router oscillation near threshold boundaries.
- Loss cluster: transfer-driven + complexity-induced instability.
- Edge type: mixed, model-selection sensitive.

### MR-SPREAD-FADE
- Wins: occasional reversals in spread-dislocated states.
- Loses: synthetic spread proxy mismatches real liquidity.
- Loss cluster: liquidity-driven adverse selection.
- Edge type: liquidity proxy-dependent (not accepted).

## Candidate-level dominant failure class
- C001-C003: Directional+Friction
- C004-C005: Support+Friction
- C006-C008: Transfer+Sample
- C009-C010: Sizing+Sample
- C011: Complexity+Transfer
- C012: Liquidity+Proxy

## Governance use
- Promotion requires no unresolved dominant class in Liquidity+Proxy or Sizing+Sample severe bands.
- Quarantine if dominant class is Liquidity+Proxy without validated depth feed.
