# M0 Live Readiness Checklist (Auth-Gated)

Status: **PREPARED / BLOCKED ON AUTH**

This checklist is designed to enable immediate live validation **after** auth is explicitly cleared.
Do **not** treat completion of non-auth items as permission to run live.

## Gate Condition (must be true before any live validation)
- [ ] **AUTH_CLEAR_SIGNAL == PASSED** (explicit signal from director/auth owner)
- [ ] Auth token/session validated against intended Kalshi environment
- [ ] Account permissions confirmed for read/monitor endpoints

## Pre-Live Readiness (can be completed while auth is blocked)
- [x] Monitoring workspace and governance files present
- [x] Bootstrap runtime scaffold present (`monitoring/`, config, bootstrap runner)
- [x] Bootstrap synthetic artifact path validation completed
- [x] Hold-state reporting template prepared
- [x] One-command switch procedure documented (`monitoring/bootstrap_to_live_switch.md`)

## Immediate Post-Auth Validation Sequence (execute only after gate passes)
- [ ] Run one-command switch in `--dry-run` mode first
- [ ] Confirm command reports gate as satisfied and target mode = live-validation
- [ ] Run one-command switch in execute mode
- [ ] Verify non-synthetic output paths and timestamps
- [ ] Confirm monitoring logs include startup + first successful data pull
- [ ] Publish status update: `READY_PENDING_AUTH -> PASSED` only after evidence is captured

## Decision Rule
- If auth gate is not PASSED: **Final status = HOLD**
- If auth gate PASSED but live validation not yet executed: **READY_PENDING_AUTH**
- If auth gate PASSED and live validation evidence confirms healthy startup: **PASSED**
