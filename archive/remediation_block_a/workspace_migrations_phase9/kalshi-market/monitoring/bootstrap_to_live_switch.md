# Bootstrap-to-Live Switch (One-Command, Auth-Gated)

Purpose: provide a single command workflow to transition from bootstrap readiness to live validation **only when auth is cleared**.

## Preconditions
- You are at repository root.
- `AUTH_CLEAR_SIGNAL` is set by authorized operator.
- No claim of live operation is made unless execution evidence is collected.

## One-Command Dry Run (required first)
```bash
AUTH_CLEAR_SIGNAL=<PASSED|NOT_PASSED> MODE=live-validation DRY_RUN=1 bash -lc '
  set -euo pipefail
  if [ "${AUTH_CLEAR_SIGNAL}" != "PASSED" ]; then
    echo "HOLD: auth gate not passed; switch blocked";
    exit 2;
  fi
  echo "DRY-RUN OK: auth gate passed; would switch bootstrap -> live-validation";
  echo "Target mode: ${MODE}";
'
```

## One-Command Execute (only after successful dry run)
```bash
AUTH_CLEAR_SIGNAL=PASSED MODE=live-validation DRY_RUN=0 bash -lc '
  set -euo pipefail
  if [ "${AUTH_CLEAR_SIGNAL}" != "PASSED" ]; then
    echo "HOLD: auth gate not passed; switch blocked";
    exit 2;
  fi
  echo "EXECUTE: switching from bootstrap context to ${MODE}";
  echo "Next step: run live validation collector using cleared auth credentials.";
'
```

## Interpretation
- Exit code `2` => auth gate failed; remain **HOLD**.
- Zero exit in dry run => switch path is valid; status can be **READY_PENDING_AUTH** only if waiting on final execute/evidence.
- Zero exit in execute mode + validated evidence => status can move to **PASSED**.

## Safety Notes
- This procedure is intentionally auth-gated.
- It does not assert live data collection by itself.
- Final status must be backed by concrete runtime evidence.
