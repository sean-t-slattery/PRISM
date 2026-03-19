# KALSHI_DEMO_AUTH_ROOT_CAUSE_ANALYSIS

## Symptom
`GET /portfolio/balance` returned 401 with `INCORRECT_API_KEY_SIGNATURE`.

## Diagnosis approach
Ran signing-variant matrix via:
- `scripts/kalshi/run_demo_auth_diagnose.py`
- artifact: `runs/kalshi-demo-auth-diagnose-20260319T1956Z/kalshi_demo_auth_diagnose/diagnose.json`

## Key findings
- Signing with path `/portfolio/balance` produced 401 across tested variants.
- Signing with path `/trade-api/v2/portfolio/balance` produced 200.
- Timestamp in milliseconds was required.
- RSA-PSS variants worked once signing path included API prefix.

## Root cause judgement
Primary cause of prior 401: **path canonicalization bug** in signature input construction.

Implementation had been signing only endpoint path (`/portfolio/balance`) instead of full HTTP path including API prefix present in base URL (`/trade-api/v2/portfolio/balance`).

## Remediation applied
- Updated connector signing path logic to include base URL path prefix (without query parameters).
- Revalidated with authenticated runtime probes.
