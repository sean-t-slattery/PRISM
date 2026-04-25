# PRODUCTION_READ_ONLY_VERIFICATION

Status label: **FRESHLY RERUN THIS SESSION**

Proof command:
```bash
python3 scripts/kalshi/run_prod_read_only_verification.py
```

Primary artifact:
- `runs/kalshi-prod-readonly-20260425T030251Z/kalshi_prod_read_only/prod_read_only_verification.json`

Historical earlier proof artifact:
- `runs/kalshi-prod-readonly-20260319T2340Z/kalshi_prod_read_only/prod_read_only_verification.json`

## Observed results from the fresh rerun
- authenticated balance read: PASS
- positions read: PASS
- orders read: PASS
- user-data timestamp read: PASS
- markets read: PASS
- selected-market orderbook read: PASS

## Fresh snapshot highlights
- env: `prod`
- run_id: `kalshi-prod-readonly-20260425T030251Z`
- balance: `1000`
- portfolio_value: `0`
- selected_market: `KXQUICKSETTLE-25APR26H0050-3`
- proof timestamp: `2026-04-25T03:02:51.092356Z`

## Boundary
This document proves bounded authenticated **read-only** production access only. It does not authorize live trading and does not by itself prove the separate live workflow harness end to end.