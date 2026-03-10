# EMAIL_REPORT_VALIDATION_LAYER

## Purpose
Mandatory validation gate for all Kalshi notification report classes before any routing decision.

## Policy Defaults
- policy_mode: `deny_by_default`
- primary_internal_destination: `prism-director`
- external_send_default: `DISABLED`
- external_send_requires: explicit director-authorized send action

## Gate Behavior by Report Class

### FULL_ANALYTIC
- `PASS`  -> `ROUTE_INTERNAL` to `prism-director` (allowed)
- `FAIL`  -> `DO_NOT_ROUTE` (blocked)
- `ERROR` -> `DO_NOT_ROUTE` (blocked)
- `UNKNOWN` -> `DO_NOT_ROUTE` (blocked)

### HEARTBEAT
- Eligibility: non-analytic operational/status only (no analytic claims)
- `PASS`  -> `ROUTE_INTERNAL` to `prism-director` (allowed)
- `FAIL`  -> `DO_NOT_ROUTE` (blocked)
- `ERROR` -> `DO_NOT_ROUTE` (blocked)
- `UNKNOWN` -> `DO_NOT_ROUTE` (blocked)

### ANOMALY
- `PASS`  -> `ROUTE_INTERNAL` to `prism-director` (allowed)
- `FAIL`  -> `ROUTE_INTERNAL_ALERT` to `prism-director` (allowed internal-only)
- `ERROR` -> `ROUTE_INTERNAL_ALERT` to `prism-director` (allowed internal-only)
- `UNKNOWN` -> `ROUTE_INTERNAL_ALERT` to `prism-director` (allowed internal-only)

## Validation Failure Conditions
- data_failure
- stat_failure
- math_failure

## Unmapped Fallback
- Any unmapped class/state -> `DO_NOT_ROUTE` (blocked)
