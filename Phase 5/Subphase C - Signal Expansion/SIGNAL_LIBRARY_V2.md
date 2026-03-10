# SIGNAL_LIBRARY_V2

Generated: 2026-03-10 (America/Chicago)
Scope: Moderate expansion of alpha signals beyond simple threshold/parameter variants.

## Design Principles
- **Material distinctness**: each family uses a different causal hypothesis (microstructure, disagreement, regime conditioning, etc.).
- **Implementation realism**: definitions align to fields likely available in PRISM/Kalshi snapshots (price, posterior, liquidity, volume, timestamp, category tags).
- **Failure-aware**: each signal includes known invalidation cases.

## Signal Families

| Family ID | Family Name | Type | Core Hypothesis | Distinctness Anchor |
|---|---|---|---|---|
| SF1 | Posterior-Market Mispricing | Baseline edge | Model posterior exceeds market-implied probability after costs | Fundamental valuation disagreement |
| SF2 | Market-Structure Pressure | Market-structure | Local book/quote structure contains short-horizon directional information | Uses liquidity/imbalance geometry, not posterior |
| SF3 | Cross-Market Relative Value | Cross-family / RV | Related contracts should satisfy consistency constraints; deviations mean-revert or repriced | Uses pair/spread relationships |
| SF4 | Disagreement & Ensemble Dispersion | Cross-family / disagreement | Higher model disagreement predicts weaker edge realization unless gated | Uses disagreement magnitude as quality filter |
| SF5 | Category/Regime-Conditional Edge | Regime-conditional | Signal efficacy varies by category, event horizon, and activity regime | Explicit conditional activation |
| SF6 | Temporal Update Dynamics | Time dynamics | Price/posterior update speed and acceleration predict continuation vs exhaustion | Uses state change process, not static levels |

## Signal Specifications (V2)

| Signal ID | Family | Signal Name | Definition (high level) | Required Inputs | Typical Horizon | Primary Failure Modes |
|---|---|---|---|---|---|---|
| S1 | SF1 | Net Edge Score | `(posterior - market_prob) - estimated_cost` | posterior, market_prob, cost estimate | 1h–multi-day | Posterior calibration drift; stale market quotes |
| S2 | SF1 | Conviction-Weighted Edge | `Net Edge * confidence_weight` (confidence from model uncertainty proxy) | S1 + confidence proxy | 1h–multi-day | Confidence proxy mis-specified; overconfidence in thin markets |
| S3 | SF2 | Liquidity Imbalance Pressure | Normalized buy/sell-side depth imbalance proxy from quote/liquidity shifts | bid/ask or liquidity proxy, timestamp | minutes–hours | Hidden liquidity; spoof-like transient changes |
| S4 | SF2 | Spread Compression Breakout | Detect rapid spread narrowing + directional price impulse | spread proxy, mid/last price path | minutes–hours | False breakouts during low participation |
| S5 | SF2 | Liquidity Vacuum Risk | Abrupt depth/liquidity drop flags slippage and asymmetric repricing risk | liquidity level + first difference | minutes–hours | Data jitter interpreted as structural vacuum |
| S6 | SF3 | Intra-Category Z-Relative Edge | Z-score of contract edge within same category/time bucket | category, edge values cross-section | hours–days | Category mix shift; small sample cross-section |
| S7 | SF3 | Coupled-Market Consistency Gap | Difference between logically linked contracts (e.g., complements/related outcomes) | linked market map, probs/posteriors | hours–days | Bad linkage map; delayed co-integration |
| S8 | SF4 | Model-vs-Market Disagreement Magnitude | Absolute disagreement level used as gating variable (too high may imply model blind spot) | posterior, market_prob | hours–days | Rejecting true high-alpha dislocations |
| S9 | SF4 | Signal Family Consensus Score | Agreement across independent families (valuation + structure + momentum/dynamics) | outputs of S1/S3/S10 etc. | minutes–days | Correlated errors masquerading as consensus |
| S10 | SF6 | Update Velocity Differential | `d(posterior)/dt - d(market_prob)/dt`; tracks who updates faster | time series posterior & market prob | minutes–hours | Timestamp irregularity; smoothing bias |
| S11 | SF6 | Edge Acceleration | Second-difference of net edge to separate emergent trends from noise | edge time series | minutes–hours | Overreaction to noisy discrete jumps |
| S12 | SF5 | Regime-Conditional Activation | Binary/continuous gate based on category × time-to-settlement × activity regime | category, TTS, volume/liquidity regime | all | Regime classifier instability; data sparsity in rare regimes |

## Family Coverage vs Requirement
- **Market-structure family present**: SF2.
- **Cross-family/disagreement/relative-value family present**: SF3 and SF4.
- **Category/regime-conditional family present**: SF5.

## Prioritization (Moderate Expansion)
- **Tier 1 (implement first):** S1, S3, S6, S9, S12
- **Tier 2 (after validation):** S4, S5, S7, S10
- **Tier 3 (research/optional):** S2, S8, S11
