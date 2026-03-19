# PHASE19_ADVERSARIAL_SCENARIO_SPEC

## Objective
Harden Phase 19 persistence/accounting confidence beyond deterministic happy-path scenarios.

## Scenario families
1. Duplicate burst replay across restart boundary.
2. Interleaved multi-session replay (concurrent-like ordering stress).
3. Fuzzed randomized fill stream with overlapping replay chunks.
4. Multi-restart with mark-to-market events between resumes.
5. Failure-path injection (malformed fill rejection + recovery replay).
6. Cross-market inventory/exposure consistency stress.

## Canonical runner
- `scripts/phase19/run_phase19_adversarial_scenarios.py`

## Output artifacts
- `PHASE19_ADVERSARIAL_SCENARIO_RESULTS.csv`
- `runs/phase19_state/adversarial/*/scenario_result.json`
- `runs/phase19_state/adversarial/summary.json`

## Boundary
- Paper-only accounting integrity testing.
- No live exchange execution claims.
