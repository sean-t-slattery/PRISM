# PHASE22 Long-Horizon PnL Report (Provisional)

## Verdict
- **PROVISIONAL ONLY** — no true multi-week continuous paper-run evidence is present.
- This report summarizes currently available short-window artifacts only.

## Evidence Used
- `runs/STAGE3C_20260306T054554Z/stage10_paper_desk/pnl_attribution_report.json`
- `runs/STAGE3C_20260306T054554Z/stage10_paper_desk/trade_journal.csv`
- `runs/STAGE3C_20260306T054554Z/stage10_paper_desk/portfolio_state_log.csv`
- `runs/phase22_pnl_drawdown_snapshot.json`

## Snapshot Metrics (short-run)
- Starting capital: **$300.00**
- Ending cash: **$237.50**
- Realized PnL total: **-$62.50**
- Executed trades: **7**
- Segment mix: historical replay + forward paper sim

## Interpretation Constraints
- Duration is seconds-scale, not days/weeks.
- No daily mark-to-market equity series across multiple sessions.
- No statistical stability claim is made.

## What is Missing for Long-Horizon PnL Validation
1. 28+ consecutive daily PnL snapshots.
2. Session boundary accounting (open/close carry).
3. Restart-linked equity continuity checks.
4. Regime/market-conditional attribution over time.

## Conservative Conclusion
Current evidence demonstrates that PnL accounting files are generated and internally coherent for a short run. It does **not** validate long-horizon profitability or robustness.