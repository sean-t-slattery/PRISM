# Kalshi Auth Rebind Runbook

## Purpose
Re-bind Kalshi API credentials so `KALSHI_KEY_ID` matches the exact private key used for request signing.

## Preconditions
- You have Kalshi account access with API credential management permissions.
- You can securely store/update the new private key on host at `/secrets/kalshi_private_key.pem` (or update env path accordingly).

## Rebind Steps (Human/Operator)
1. In Kalshi API credential UI, revoke/disable the currently failing API key.
2. Create a **new API key pair**.
3. Save:
   - New key ID → `KALSHI_KEY_ID`
   - New private key PEM → file on host (`chmod 600`), e.g. `/secrets/kalshi_private_key.pem`
4. Update runtime environment:
   - `KALSHI_KEY_ID=<new_key_id>`
   - `KALSHI_PRIVATE_KEY_PATH=/secrets/kalshi_private_key.pem`
   - `KALSHI_BASE_URL=https://api.elections.kalshi.com/trade-api/v2`
5. Restart/reload the process/session that injects these environment variables.

## Exact Verification Command
Run this exact command block after rebinding:

```bash
TS=$(python3 - <<'PY'
import time
print(int(time.time()*1000))
PY
)
MSG="${TS}GET/portfolio/balance"
SIG=$(printf '%s' "$MSG" | openssl dgst -sha256 -sign "$KALSHI_PRIVATE_KEY_PATH" | base64 -w0)

curl -sS -D /tmp/kalshi_auth_headers.txt \
  -H "KALSHI-ACCESS-KEY: $KALSHI_KEY_ID" \
  -H "KALSHI-ACCESS-TIMESTAMP: $TS" \
  -H "KALSHI-ACCESS-SIGNATURE: $SIG" \
  "$KALSHI_BASE_URL/portfolio/balance"
```

## Expected Outcome
- Success target: **HTTP 200** with portfolio balance payload.
- If still failing with `INCORRECT_API_KEY_SIGNATURE`, treat as unresolved key-binding issue and rotate credentials again, ensuring no stale key ID/private key values are cached.
