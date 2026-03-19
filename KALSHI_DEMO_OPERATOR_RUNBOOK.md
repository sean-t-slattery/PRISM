# KALSHI_DEMO_OPERATOR_RUNBOOK

## Scope
Kalshi DEMO integration operations for PRISM. Not production authorization.

## Required environment
Set locally (untracked):
- `KALSHI_ENV=demo`
- `KALSHI_DEMO_API_ROOT=https://demo-api.kalshi.co/trade-api/v2`
- `KALSHI_DEMO_API_KEY_ID=<demo key id>`
- `KALSHI_DEMO_PRIVATE_KEY_PATH=<local pem path>`

## Setup steps
1. Place demo private key in local git-ignored path.
2. Restrict file permissions (`chmod 600`).
3. Load env from local file (example):
   - `. ./.secrets/kalshi_demo.env`

## Auth verification
```bash
python3 scripts/kalshi/run_demo_auth_verification.py --run-id <RUN_ID>
```

## Read-only smoke
```bash
python3 scripts/kalshi/run_demo_read_only_smoke.py --run-id <RUN_ID>
```

## Optional write-gate dry run (no execution)
```bash
python3 scripts/kalshi/run_demo_write_smoke_gated.py --run-id <RUN_ID>
```

## Safety notes
- Do not commit secrets.
- Do not switch to `KALSHI_ENV=prod` in this pass.
- Successful market-data reads do not imply account-auth success.
