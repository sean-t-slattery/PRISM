# Phase 16 — Market Expansion Report (Evidence-Based, Paper-Only)

## Objective
Identify better deployment contexts for Phase 16 candidate families under $300 limits using aligned and non-aligned market scans.

## Evidence basis
- `Phase 16/PHASE16_MARKET_EXPANSION_SCORING_TABLE.csv`
- Market clusters observed include:
  - `KXMVECROSSCATEGORY`
  - `KXMVESPORTSMULTIGAMEEXTENDED`
  - `KXMVEOSCARS`

## Expansion framework

### A) Aligned contexts (priority)
Definition: contexts structurally similar to current training/test distribution and feature availability.
- Cross-category event contracts with stable resolution cadence
- Sports multi-game aggregates with clear settlement rules

Expected benefits:
- better transfer reliability
- lower label ambiguity
- more consistent support-depth accumulation

### B) Non-aligned contexts (exploration lane)
Definition: contexts with differing event dynamics but compatible trade-data feature extraction.
- Entertainment/event clusters (e.g., awards)
- sparse-liquidity thematic events

Expected risks:
- transfer collapse
- liquidity-driven slippage spikes
- context-specific directional bias

## Selection policy
1. Try aligned contexts first for promoted families (F1/F2/F3).
2. Route non-aligned contexts primarily to revise/quarantine candidates for stress characterization.
3. Maintain orderbook features as optional secondary evidence only.

## Market route decisions
- FIX_HERE: refine in current high-support cross-category clusters.
- TRY_ELSEWHERE: deploy promotable families to adjacent aligned clusters with lower price points.
- TRY_SOMETHING_NEW: test simplified architectures in non-aligned contexts with strict risk caps.

## Small-cap fit requirements for expansion
A market context is expansion-eligible only if:
- expected contract granularity allows sub-$25 incremental entries,
- slippage/fee stress at 50–80 bps does not eliminate edge,
- support depth expected to reach local N>=12 for decision buckets.

## Conclusion
Evidence supports expansion from current core clusters into adjacent aligned markets first, while using non-aligned markets as controlled exploration lanes. This preserves empirical discipline and $300 viability.
