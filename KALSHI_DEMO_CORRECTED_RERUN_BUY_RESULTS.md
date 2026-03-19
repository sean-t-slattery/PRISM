# KALSHI_DEMO_CORRECTED_RERUN_BUY_RESULTS

## Run
- script: `scripts/kalshi/run_demo_corrected_trade_cycle.py`
- run id: `kalshi-demo-corrected-rerun-20260319T2126Z`
- artifact: `runs/kalshi-demo-corrected-rerun-20260319T2126Z/kalshi_demo_corrected_trade_cycle/trade_cycle.json`

## Buy submission
- endpoint: `POST /portfolio/orders`
- buy notional target: 990 cents (~$9.90)
- response: accepted with order object and order_id
- returned status: `canceled`
- fill_count_fp: `0.00`

## Interpretation
A real bounded venue-side buy submission occurred, but no fill was recorded.
