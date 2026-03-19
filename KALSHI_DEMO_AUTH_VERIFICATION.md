# KALSHI_DEMO_AUTH_VERIFICATION

## Contract verified
- Required headers present:
  - `KALSHI-ACCESS-KEY`
  - `KALSHI-ACCESS-TIMESTAMP`
  - `KALSHI-ACCESS-SIGNATURE`
- Signature input:
  - `timestamp_ms + HTTP_METHOD + path_without_query`
- Canonical path detail for this API root:
  - path must include API prefix (`/trade-api/v2/...`) because it is part of the request path.

## Runtime verification (post-remediation)
- Script: `scripts/kalshi/run_demo_auth_verification.py`
- Run: `kalshi-demo-auth-20260319T2000Z`
- Endpoint: `GET /portfolio/balance`
- Result: **PASS (HTTP 200)**
- Artifact: `runs/kalshi-demo-auth-20260319T2000Z/kalshi_demo_auth/auth_verification.json`

## Root-cause reference
See `KALSHI_DEMO_AUTH_ROOT_CAUSE_ANALYSIS.md`.
