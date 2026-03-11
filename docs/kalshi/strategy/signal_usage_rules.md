# Signal Usage Rules (M4)

## Status
BLOCKED — source files exist but are not valid for use.

## Accepted Signal Inputs (Required)
- `/home/node/.openclaw/workspace/kalshi-signal/mispricing_signals.csv`
- `/home/node/.openclaw/workspace/kalshi-signal/signal_summary.json`

## Observed Current State
- CSV reports: `status=BLOCKED`, `reason=Alignment dataset unavailable`, `n_signals=0`.
- Summary reports: stage blocked at `M3_PRISM_SIGNAL_ALIGNMENT`, decision `BLOCKED`, SNER `INVALID`.

## Validation Requirements Before Any Use
1. Pipeline summary status must be pass/ready (not BLOCKED).
2. Validated signal count must be > 0.
3. Required per-signal fields must be present and non-null.
4. Summary must include methodology/version and successful validation outcomes.

## Usage Constraints
- Use only validated signals from a passing summary state.
- Drop all signals when upstream status is BLOCKED/INVALID.
- No manual edits to signal payloads before execution.

## Fallback Behavior (current)
- Enforce **NO TRADE** mode.
- Keep recommendation constrained until missing upstream dependencies are restored and validation rerun succeeds.