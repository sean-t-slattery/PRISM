# KALSHI_DEMO_AUTH_VERIFICATION

## Contract checked
- Headers required: `KALSHI-ACCESS-KEY`, `KALSHI-ACCESS-TIMESTAMP`, `KALSHI-ACCESS-SIGNATURE`
- Signature payload: `timestamp_ms + method + path_without_query`
- Path signing excludes query parameters.

## Implementation updates
- `src/prism_kalshi_live/connectors/kalshi_rest.py`
  - explicit `KALSHI_ENV` boundary (`demo` vs `prod`)
  - demo env vars supported (`KALSHI_DEMO_*`)
  - RSA-PSS SHA-256 signing implemented
  - signed header injection on requests

## Focused verification
- Unit tests:
  - `tests/test_kalshi_demo_auth_signing.py` validates signed header presence and path-without-query behavior.

## Runtime probe
- Script: `scripts/kalshi/run_demo_auth_verification.py`
- Endpoint exercised: `GET /portfolio/balance` on demo API root.
- Result in this pass: **401 Unauthorized** (auth not accepted for account endpoint).
- Artifact: `runs/kalshi-demo-auth-20260319T1930Z/kalshi_demo_auth/auth_verification.json`

## Judgement
- Signing contract is implemented and unit-validated.
- Runtime account-auth acceptance remains unresolved for supplied key material.
