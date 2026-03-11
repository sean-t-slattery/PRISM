# REMEDIATION BLOCK A — Repository Cleanup / Canonicalization Report

Date: 2026-03-11
Repo: `/repo/prism/PRISM`
Scope: `external/workspace_migrations/*`, `data/phase9/*`, `runs/_infra/*`

## Objective
Eliminate Phase 9 migration residue and non-canonical active paths while preserving traceability and ensuring active workflow wiring uses canonical repository paths only.

## Actions Taken

### 1) Migration residue archived (traceable, not destroyed)
#### A. `external/workspace_migrations/phase9/*`
- **Action:** Moved to archive
- **From:** `external/workspace_migrations/phase9/`
- **To:** `archive/remediation_block_a/workspace_migrations_phase9/`
- **Rationale:** Files were duplicate copies of already-canonical content under `docs/`, `src/`, and `scripts/` (verified content-equivalent before move).

#### B. `data/phase9/*`
- **Action:** Moved to archive
- **From:** `data/phase9/`
- **To:** `archive/remediation_block_a/data_phase9/`
- **Rationale:** No active code references found; directory was migration-era residue.

### 2) Non-canonical infra state path canonicalized
#### C. `runs/_infra/*`
- **Action:** Relocated active infra files into canonical data namespace
- **From:** `runs/_infra/`
- **To:** `data/live_kalshi/infra/`
- **Moved files:**
  - `global_kill_switch.json`
  - `live_state_store.json`
  - `paper_orders.jsonl`
- **Rationale:** `_infra` under `runs/` is run-output-adjacent and non-canonical for persistent infra state. Canonicalized to stable data domain path.

### 3) Code/docs rewired to canonical infra path
Updated path references:
- `src/prism_director/workflows/registry.py`
- `src/prism_director/live_kalshi/workflow.py`
- `scripts/run_live_kalshi_prism_test.py`
- `PHASE9_SERVICE_REGISTRY.md`

Path replacements:
- `runs/_infra/global_kill_switch.json` -> `data/live_kalshi/infra/global_kill_switch.json`
- `runs/_infra/live_state_store.json` -> `data/live_kalshi/infra/live_state_store.json`
- `runs/_infra/paper_orders.jsonl` -> `data/live_kalshi/infra/paper_orders.jsonl`

## Verification Evidence

### Duplicate check (workspace_migrations -> canonical targets)
All mapped pairs were byte-identical prior to archive move (SHA-256 equality check):
- runbook/schema/monitoring/notification/signal/strategy files listed in `PHASE9_FILE_MIGRATION_MAP.md`.

### Hidden dependency scan
- Searched repository references for:
  - `external/workspace_migrations/phase9`
  - `data/phase9`
  - `runs/_infra`
- Result:
  - **No active code/scripts references** remain to old paths.
  - Remaining mentions of `external/workspace_migrations/phase9` are historical documentation notes only.

### Runtime wiring sanity check
Executed mock workflow (no live trading):
- Command: `python scripts/run_live_kalshi_prism_test.py --run-id BLOCKA_CANON_CHECK --markets DEMO1 --max-batches 1 --batch-size 5 --mock`
- Result: success; infra snapshot confirms canonical paths in use:
  - `data/live_kalshi/infra/global_kill_switch.json`
  - `data/live_kalshi/infra/live_state_store.json`
  - `data/live_kalshi/infra/paper_orders.jsonl`

## Post-remediation state
- `external/workspace_migrations/phase9` -> removed from active tree (archived)
- `data/phase9` -> removed from active tree (archived)
- `runs/_infra` -> removed from active tree (relocated + rewired)
- Canonical infra state location now: `data/live_kalshi/infra/`

## Traceability ledger
Archived/moved roots:
- `archive/remediation_block_a/workspace_migrations_phase9/`
- `archive/remediation_block_a/data_phase9/`

Canonical active roots:
- `docs/kalshi/...`
- `scripts/kalshi/...`
- `src/prism_kalshi_live/...`
- `data/live_kalshi/infra/...`

No git push performed.
