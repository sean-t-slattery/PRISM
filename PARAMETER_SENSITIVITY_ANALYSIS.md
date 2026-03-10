# Parameter Sensitivity Analysis

All scenarios below draw their range anchors from the observed values in `PARAMETER_ESTIMATION_RESULTS.csv` (timestamped 2026-03-09T03:50–03:51 UTC) to keep interpretations grounded in artifact data rather than extrapolated heuristics.

## 1. Liquidity Threshold
- **Parameter group:** Depth-to-trade percentile that gates execution only when order-book depth exceeds the configured minimum.
- **Scenario range:** Low = 0.0, Base = 0.0, High = 0.0 (all 30 snapshots reported zero liquidity; the artifact provides only an interim fallback value).
- **Expected effect:** Raising the threshold (once valid depth data arrives) should trim trade count, stabilize edge, and curb drawdown by insisting on deeper books.
- **Failure mode:** Too strict a threshold above the actual depth availability starves the strategy; too loose a threshold (below the knee provided by future depth data) floods it with thin-book trades and slippage.

## 2. Volume Threshold
- **Parameter group:** Cross-sectional volume quantile that decides which snapshots qualify for trading.
- **Scenario range:** Low = 87.8 contracts/snapshot, Base ≈ 198.4 (midpoint), High = 308.95, derived from the 40th–85th percentile band in the CSV.
- **Expected effect:** Higher thresholds reduce trade count while enhancing edge stability and drawdown control because only thick-volume periods remain.
- **Failure mode:** Overly restrictive thresholds leave large temporal gaps with no trades, while overly permissive settings admit noisy volume days and execution slips.

## 3. Minimum Temporal Snapshots per Contract
- **Parameter group:** Snapshot floor per contract to stabilize estimator variance before trading.
- **Scenario range:** Low = 3.0, Base = 4.0, High = 5.0, matching the conservative floor tied to the empirical convergence knee.
- **Expected effect:** Increasing the floor slows trade count but tightens edge stability and drawdown proxies by relying on more converged statistics.
- **Failure mode:** Too many snapshots make the strategy lag and miss quick opportunities; too few leave it vulnerable to high-variance signals and drawdown spikes.

## 4. Look-Ahead Cutoff Window Before Settlement
- **Parameter group:** Minutes of pre-settlement data excluded to limit settlement noise exposure.
- **Scenario range:** Low = 5.0 min, Base = 17.5 min, High = 30.0 min (CSV temporary policy band).
- **Expected effect:** Longer windows slightly reduce data but bolster edge stability and drawdown control by discarding late-stage volatility.
- **Failure mode:** A window that is too long erases legitimate price moves and stalls belief updates; too short leaves settlement chaos corrupting estimates.

## 5. Execution Simulation Trade Size Assumptions
- **Parameter group:** Assumed slice size relative to historical volume.
- **Scenario range:** Low = 1.13 contracts, Base ≈ 3.39, High = 5.65 (derived from the 1%–5% median-volume proxy).
- **Expected effect:** Smaller assumed sizes permit more draws and reduce impact variance; larger sizes stress liquidity and raise drawdown potential.
- **Failure mode:** Unrealistically small sizes ignore fill needs, while oversized slices produce inflated impact and risk sizing blow-ups when liquidity is weak.

## 6. Strategy Entry Threshold
- **Parameter group:** Signal posterior-minus-market probability quantile needed to trigger an entry.
- **Scenario range:** Low = 0.00061, Base ≈ 0.000805, High = 0.001 (upper tail of the sparse positive edge distribution).
- **Expected effect:** Higher thresholds lower trade count but filter noise, strengthening edge stability and reducing drawdown spikes.
- **Failure mode:** Thresholds that are too high starve the strategy; thresholds that are too low admit false positives and elevate drawdown through poor entries.

## 7. Strategy Exit Threshold
- **Parameter group:** Signal decay/profit metric quantile that dictates exit.
- **Scenario range:** Low = 0.0, Base = 0.00025, High = 0.0005, reflecting the near-zero exit band observed in the CSV.
- **Expected effect:** Tighter exits cut turnover and drawdown but can clip winners; looser exits can improve captures but risk letting losers run.
- **Failure mode:** Overly tight exits increase opportunity cost; overly loose exits inflate drawdown by extending losing trades past regime shifts.

## 8. Signal Persistence Threshold
- **Parameter group:** Required consecutive-snapshot duration before acting on a signal.
- **Scenario range:** Low = 2.0, Base = 2.5, High = 3.0 consecutive snapshots (interim persistence floor from available artifacts).
- **Expected effect:** Higher persistence lowers trade count while improving edge stability and drawdown resiliency by filtering transient noise.
- **Failure mode:** Excessive persistence makes the strategy unresponsive; insufficient persistence invites whipsaw trades and drawdown spikes.

## 9. Settlement Convergence Exclusion Window
- **Parameter group:** Minutes before settlement excluded to avoid noisy convergence residuals.
- **Scenario range:** Low = 2.0 min, Base = 6.0 min, High = 10.0 min (conservative interim band from artifacts lacking convergence history).
- **Expected effect:** A wider window trims the sample but stabilizes edge estimates and drawdown by sidelining settlement reversals.
- **Failure mode:** Too wide a window wastes data and weakens statistics; too narrow leaves settlement-driven noise in the model, inflating drawdowns.
