# Phase 9 Service Registry Update

## Canonical live infra services
- `src/prism_director/live_kalshi/kill_switch.py` → `GlobalKillSwitchService`
- `src/prism_director/live_kalshi/state_store.py` → `PersistentStateStore`
- `src/prism_director/live_kalshi/paper_order_router.py` → `PaperOrderRouter`
- `src/prism_director/live_kalshi/service_registry.py` → `build_live_infra_services(...)`

## Workflow wiring
- `src/prism_director/workflows/registry.py`
  - `LIVE_KALSHI_PRISM_TEST.knobs.infra_services` now provides canonical paths:
    - `data/live_kalshi/infra/global_kill_switch.json`
    - `data/live_kalshi/infra/live_state_store.json`
    - `data/live_kalshi/infra/paper_orders.jsonl`

- `src/prism_director/live_kalshi/workflow.py`
  - Initializes infra services via `build_live_infra_services`
  - Applies global kill-switch in event loop
  - Persists per-market posterior state
  - Routes explicit paper-order intents (paper-only)
