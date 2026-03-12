# Phase 16 — New Strategy Library (Repo-Native, Paper-Only)

## Active candidate families

### F1 — EA-USZ (PROMOTE)
- Entry: uncertainty-scaled z-edge thresholds.
- Sizing: tiered ($7.5/$15/$22.5), capped by $300 constraints.
- Controls: support gate + transfer gate + friction gate.
- Why materially distinct: replaces threshold-only logic with uncertainty normalization and governance gates.

### F2 — LQ-GATED (PROMOTE)
- Entry: directional edge only after quality/support gates pass.
- Sizing: fixed/marginal notional, stress-mode concurrency reduction.
- Controls: width max + support + net-edge gate.
- Why materially distinct: decision process is gate-first, not threshold-first.

### F3 — CTS-BAG (PROMOTE)
- Entry: context-specialist bagged vote with OOD-penalized weights.
- Sizing: agreement-dependent; HOLD when specialist agreement low.
- Controls: per-specialist support and OOD retention constraints.
- Why materially distinct: ensemble transfer objective not present in legacy stack.

## Revision queue

### F4 — KELLY-LITE (REVISE)
- Keep constrained fractional sizing but tighten caps, strengthen drawdown throttles.

### F5 — META-BLEND (REVISE)
- Simplify router to monotone/low-variance decision surfaces before rerun.

## Quarantine

### F6 — MR-SPREAD-FADE (QUARANTINE)
- Blocked pending validated real orderbook depth integration.

## Retired baseline

### L1 — LegacyThresholdSet (RETIRE)
- Retained only for historical comparison; removed from active promotion set.

## Common hard gates (all active candidates)
1. Repo-native implementation only
2. Materially distinct from threshold-only directional strategy
3. $300 small-cap feasibility scored and recorded
4. Explicit failure-mode attribution recorded
5. Trade-data-first compatibility guaranteed
