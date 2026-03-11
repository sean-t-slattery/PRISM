# Phase 8 — Control Plane Spec

## Scope

Phase 8 introduces a repo-native control plane pretrade validator and trigger engine with deterministic row-level reason codes.

## Components

- `src/prism_director/stage8/control_plane.py`
  - `PretradeValidator`: pretrade checks and deterministic reject coding.
  - `TriggerEngine`: maps validation outcomes into control-plane actions.
  - `default_trigger_table()`: canonical reason->action/severity mapping.

## Validation Checks

1. Duplicate protection: `order_id` and `nonce` uniqueness.
2. Required field and type checks.
3. Metadata integrity: `strategy_id`, `signal_version`, `checksum`, `event_ts`.
4. Market whitelist enforcement.
5. Price bounds (`min_price <= price <= max_price`).
6. Quantity bounds (`min_qty <= qty <= max_qty`).
7. Capital sufficiency (`price * qty <= account_capital[account_id]`).
8. Per-order notional limit (`price * qty <= max_notional_per_order`).

## Deterministic Reason Codes

Priority order is fixed:

1. `E_DUPLICATE_ORDER`
2. `E_DUPLICATE_NONCE`
3. `E_MISSING_FIELD`
4. `E_BAD_TYPE`
5. `E_METADATA_INTEGRITY`
6. `E_MARKET_NOT_WHITELISTED`
7. `E_PRICE_OUT_OF_BOUNDS`
8. `E_QTY_OUT_OF_BOUNDS`
9. `E_CAPITAL_INSUFFICIENT`
10. `E_NOTIONAL_LIMIT`
11. `OK`

## Trigger Actions

- `OK` -> `PLACE_ORDER` (`info`)
- Any `E_*` code -> `BLOCK_ORDER` (`high`)

See `Phase 8/Data Tables/TRIGGER_TABLE.csv`.
