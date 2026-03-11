# Strategy Definition (M4)

## Status
BLOCKED — signal artifacts are present but invalid for strategy instantiation.

## Input Dependency Check
- `mispricing_signals.csv`: **PRESENT** (`status=BLOCKED`, `n_signals=0`, reason: `Alignment dataset unavailable`)
- `signal_summary.json`: **PRESENT** (`stage=M3_PRISM_SIGNAL_ALIGNMENT`, `status=BLOCKED`, `decision=BLOCKED`)

## Strategy Construction Outcome
No deployable strategy was instantiated because there are zero validated signals and upstream alignment/SNER checks are invalid.

## Conditional Strategy Framework (activation-gated)
1. **Signal Eligibility**
   - Require `status=OK` (or equivalent pass state) at pipeline summary level.
   - Require non-zero validated signal count and complete per-signal fields (market id, side, edge, confidence, timestamp).
2. **Entry Logic (Conditional)**
   - Enter only when validated edge exceeds configured `edge_min` and liquidity/spread checks pass.
3. **Exit Logic (Conditional)**
   - Exit on mean-reversion target, invalidation trigger, or pre-resolution time cutoff.
4. **Execution Discipline**
   - No discretionary overrides when validation gates fail.

## Current Blockers (from summary)
- Missing market input: `/home/node/.openclaw/workspace/kalshi-market/price_history.csv`
- Missing contract metadata: `/home/node/.openclaw/workspace/kalshi-data/contracts.json`
- Missing specification: `MONITORING_METRIC.md`
- SNER status: `INVALID`

## Governance Note
Until upstream data and validation blockers are resolved, M4 remains constrained and non-deployable.