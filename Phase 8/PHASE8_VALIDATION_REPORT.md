# Phase 8 Validation Report

- generated_at: 2026-03-11T06:31:11.870605Z
- rows_total: 8
- rows_valid: 1
- rows_invalid: 7

## Reason-code distribution

- E_DUPLICATE_NONCE: 1
- E_DUPLICATE_ORDER: 1
- E_MARKET_NOT_WHITELISTED: 1
- E_METADATA_INTEGRITY: 1
- E_NOTIONAL_LIMIT: 1
- E_PRICE_OUT_OF_BOUNDS: 1
- E_QTY_OUT_OF_BOUNDS: 1
- OK: 1

## Output artifacts

- `Phase 8/Data Tables/TRIGGER_TABLE.csv`
- `Phase 8/Data Tables/DRYRUN_VALIDATION_ROWS.csv`

## Execution outputs

### Dryrun command

`PYTHONPATH=. python scripts/dryrun_phase8_control_plane.py`

```json
{
  "rows_total": 8,
  "rows_valid": 1,
  "rows_invalid": 7,
  "reason_counts": {
    "OK": 1,
    "E_MARKET_NOT_WHITELISTED": 1,
    "E_PRICE_OUT_OF_BOUNDS": 1,
    "E_QTY_OUT_OF_BOUNDS": 1,
    "E_NOTIONAL_LIMIT": 1,
    "E_METADATA_INTEGRITY": 1,
    "E_DUPLICATE_ORDER": 1,
    "E_DUPLICATE_NONCE": 1
  },
  "report_path": "Phase 8/PHASE8_VALIDATION_REPORT.md"
}
```

### Unit test command

`PYTHONPATH=. pytest -q tests/test_stage8_control_plane.py`

```text
....                                                                     [100%]
4 passed in 0.02s
```
