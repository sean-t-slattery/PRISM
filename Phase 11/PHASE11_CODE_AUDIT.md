# Phase 11 — Code Audit and Controls

## Files introduced

- `src/prism_director/stage11/workflow.py`
- `src/prism_director/stage11/__init__.py`
- `scripts/run_phase11_autocorrection.py`

## Control objectives

1. **Underperformance detection is explicit and reproducible**
   - Metrics are read from Stage 7 strategy summary table.
   - Thresholds are serialized to `PHASE11_POLICY_CONFIG.json`.

2. **Correction actions are governed**
   - Actions limited to `retain`, `demote`, `quarantine`.
   - Reasons are persisted in both CSV and JSON logs.

3. **Reranking is bounded**
   - Quarantined strategies are excluded from active tier.
   - Demoted strategies are retained in watchlist tier.

4. **Research routing is mandatory for non-retained strategies**
   - Queue includes destination, priority, and required return artifacts.

5. **No execution side effects**
   - No trade placement.
   - Writes are restricted to `runs/<run_id>/stage11/`.

## Safety/claim boundary checks

- No claim of empirical dominance or tradable alpha generation.
- Artifacts are policy and diagnostics outputs only.
- Compatible with `paper/prism/PRISM_CLAIM_BOUNDARIES.md` sections on validation boundaries and financial framing.
