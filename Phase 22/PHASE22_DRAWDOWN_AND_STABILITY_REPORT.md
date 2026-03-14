# PHASE22 Drawdown and Stability Report (Provisional)

## Verdict
- **PROVISIONAL**
- Drawdown result is computed from short sample only; no multi-week stability inference is warranted.

## Data Sources
- `runs/STAGE3C_20260306T054554Z/stage10_paper_desk/portfolio_state_log.csv`
- `runs/phase22_pnl_drawdown_snapshot.json`

## Computed Snapshot
- Max drawdown (absolute): **$75.00**
- Max drawdown (% of observed peak cash): **26.087%**
- Observed points: **9**

## Stability Assessment (Conservative)
- Too few observations for robust distributional claims.
- No day-over-day volatility regime coverage.
- No confidence bounds or persistence testing possible.

## Required for Non-Provisional Stability Claim
1. 28-day equity curve with regular intervals.
2. Rolling drawdown duration/depth statistics.
3. Stress period tagging and conditional stability checks.
4. Outlier treatment policy and anomaly adjudication log.

## Conservative Conclusion
Control-path for drawdown calculation exists, but long-horizon stability remains unvalidated.