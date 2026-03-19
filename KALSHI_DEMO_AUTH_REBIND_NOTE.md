# KALSHI_DEMO_AUTH_REBIND_NOTE

## Credential status in this pass
- No credential rotation/rebind was required after root-cause isolation.
- Existing supplied demo key material authenticated successfully once signing-path bug was fixed.

## Why this matters
The prior 401 was not due to key-id/private-key mismatch; it was due to incorrect path canonicalization in signature input.

## Boundary
Credentials remain local-only in untracked secret paths.
