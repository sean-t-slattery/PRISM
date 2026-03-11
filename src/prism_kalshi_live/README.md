# prism_kalshi_live (PRISM-kalshi-owned live testing assets)

This package contains **live Kalshi testing** code, configs, fixtures, and mapping logic.

## Scope

- Read-only market data ingestion interfaces (REST/WS stubs)
- Event → PRISM evidence mapping (explicit + versioned)
- Mock-first fixtures for deterministic testing

## Hard isolation rule

- `src/prism_kalshi_live/` **MUST NOT** import from `src.prism_research.*`.
- If priors/params are needed, they must arrive only as **FrozenArtifact references** routed by **prism-director**.

## Integration

The `LIVE_KALSHI_PRISM_TEST` workflow (registered in `src/prism_director/workflows/registry.py`) uses:

- fixtures under `src/prism_kalshi_live/fixtures/` when `--mock` is enabled (default)
- mapping under `src/prism_kalshi_live/mapping/`
- event schema under `src/prism_kalshi_live/schemas/kalshi_event.schema.json`
- infra service wiring from `src/prism_director/live_kalshi/service_registry.py`

Operational runbooks and migration-era governance docs now live under `docs/kalshi/`.

## Official Kalshi API docs

Canonical API spec reference (do not copy into PRISM):
- https://docs.kalshi.com/
