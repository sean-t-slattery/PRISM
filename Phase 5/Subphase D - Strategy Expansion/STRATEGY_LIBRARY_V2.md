# STRATEGY_LIBRARY_V2

Generated: 2026-03-10 (America/Chicago)
Scope: Materially distinct strategy families mapped to the V2 signal set.

## Strategy Families (Materially Distinct)

| Strategy Family ID | Strategy Family | Core Mechanism | Primary Signals | Intended Use |
|---|---|---|---|---|
| ST1 | Directional Mispricing Capture | Trade when net mispricing exceeds cost + confidence gates | S1, S2, S12 | Baseline directional alpha extraction |
| ST2 | Microstructure Breakout/Mean-Revert Switch | Choose continuation vs fade based on spread/imbalance context | S3, S4, S5, S10 | Short-horizon opportunistic execution |
| ST3 | Relative-Value Pair/Cluster | Long/short linked contracts on consistency gap | S6, S7, S9 | Market-neutral-ish alpha from internal misalignment |
| ST4 | Disagreement-Conditioned Ensemble | Ensemble sizing increases with cross-family consensus, decreases with blind-spot disagreement | S8, S9, S12 | Robustness-focused filtering layer |
| ST5 | Event-Horizon Ladder | Different entry/exit logic by time-to-settlement buckets | S1, S10, S12 | Structured participation across lifecycle |
| ST6 | Liquidity-Adaptive Participation | Throttle or pause when liquidity vacuum risk rises | S3, S5, S12 | Execution risk control and slippage containment |
| ST7 | Cross-Sectional Rotation | Allocate to top relative edge opportunities within category constraints | S6, S9, S12 | Capital efficiency across many contracts |
| ST8 | Meta-Signal Gated Hybrid | Combine ST1+ST3+ST5 only when regime and consensus gates pass | S1, S6, S9, S12 | Portfolio-level robustness and drawdown control |

## Strategy Specifications

### ST1 — Directional Mispricing Capture
- **Entry:** Net edge above threshold; confidence and regime gates pass.
- **Exit:** Edge decays below hold threshold, opposing velocity spike, or time-stop.
- **Failure modes:** model misspecification; stale quote dependency; crowding into obvious edges.
- **Robustness concerns:** calibration drift monitoring; threshold instability across categories.

### ST2 — Microstructure Breakout/Mean-Revert Switch
- **Entry:** If spread compression + directional pressure, follow breakout; if vacuum without confirmation, fade.
- **Exit:** Structure normalization or adverse microstructure reversal.
- **Failure modes:** noisy snapshots, spoof-like transient moves, low-depth false positives.
- **Robustness concerns:** minimum activity filters; anti-churn constraints.

### ST3 — Relative-Value Pair/Cluster
- **Entry:** Consistency gap exceeds paired threshold and linkage quality passes.
- **Exit:** Gap closes or linkage invalidates.
- **Failure modes:** incorrect linkage ontology; structural regime breaks causing persistent divergence.
- **Robustness concerns:** linkage audits; concentration caps by pair family.

### ST4 — Disagreement-Conditioned Ensemble
- **Entry/Sizing:** Increase size when independent families agree; reduce/skip in high disagreement blind-spot zones.
- **Exit:** Consensus decay or disagreement spike.
- **Failure modes:** consensus built on correlated errors; delayed adaptation during regime shifts.
- **Robustness concerns:** family decorrelation checks; rolling contribution attribution.

### ST5 — Event-Horizon Ladder
- **Entry:** Separate playbooks for far/mid/near settlement windows.
- **Exit:** Window transition or pre-specified de-risking at near-settlement.
- **Failure modes:** abrupt information shocks near settlement; liquidity cliffs.
- **Robustness concerns:** per-window risk budgets; forced de-levering schedule.

### ST6 — Liquidity-Adaptive Participation
- **Entry:** Only when participation score healthy; throttle under vacuum risk.
- **Exit:** Hard stop when liquidity deteriorates beyond limits.
- **Failure modes:** missed alpha during transient illiquidity; over-conservative gating.
- **Robustness concerns:** opportunity-cost tracking; adaptive throttle calibration.

### ST7 — Cross-Sectional Rotation
- **Entry:** Rank contracts by relative edge and allocate to top decile with diversification constraints.
- **Exit:** Rank decay or replacement by stronger candidates.
- **Failure modes:** universe composition drift; overfitting rank transforms.
- **Robustness concerns:** turnover penalties; category neutrality constraints.

### ST8 — Meta-Signal Gated Hybrid
- **Entry:** Activate combined sleeves only when regime gate and consensus score both strong.
- **Exit:** Any critical gate breach; sleeve-level kill switches.
- **Failure modes:** gate lag; complexity-induced hidden interactions.
- **Robustness concerns:** component isolation backtests; kill-switch governance.

## Distinctness Check
- ST1 = valuation directional
- ST2 = microstructure state machine
- ST3 = relative-value linkage
- ST4 = disagreement-aware ensemble control
- ST5 = lifecycle/time-to-settlement architecture
- ST6 = execution/liquidity control strategy
- ST7 = cross-sectional allocator
- ST8 = portfolio meta-controller

These are distinct mechanisms, not threshold variants of one strategy.
