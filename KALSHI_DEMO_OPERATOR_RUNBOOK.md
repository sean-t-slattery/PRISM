# KALSHI_DEMO_OPERATOR_RUNBOOK

## Scope
Kalshi DEMO integration operations for PRISM. Not production authorization.

## Current status
- Read-only demo integration: ready.
- Gated write-path validation: not yet fully ready due lifecycle/cleanup observation ambiguity.

## Required environment (local only)
- `KALSHI_ENV=demo`
- `KALSHI_DEMO_API_ROOT=https://demo-api.kalshi.co/trade-api/v2`
- `KALSHI_DEMO_API_KEY_ID=<demo key id>`
- `KALSHI_DEMO_PRIVATE_KEY_PATH=<local untracked pem path>`

## Secret handling
- Keep key material only in local untracked paths (e.g., `.secrets/`).
- Restrict permissions (`chmod 600`).
- Never commit raw key material.

## Verification sequence
1. Auth verification
```bash
python3 scripts/kalshi/run_demo_auth_verification.py --run-id <RUN_ID>
```
2. Read-only smoke
```bash
python3 scripts/kalshi/run_demo_read_only_smoke.py --run-id <RUN_ID>
```
3. Gate negative tests
```bash
python3 scripts/kalshi/run_demo_write_gate_negative_tests.py --run-id <RUN_ID>
```
4. Optional bounded write validation (requires explicit gate enable + token)
```bash
python3 scripts/kalshi/run_demo_write_validation.py \
  --run-id <RUN_ID> --ticker <DEMO_TICKER> --side no --action buy \
  --order-type limit --count 1 --no-price 50 --execute --approval-token <TOKEN>
```

## Gate requirements for any write-capable attempt
- `KALSHI_ENV=demo`
- `KALSHI_DEMO_WRITE_ENABLE=1`
- explicit `--execute`
- approval token match (`KALSHI_DEMO_WRITE_APPROVAL_TOKEN`)
- bounded order constraints

## Boundary
- Demo readiness is not production readiness.
- Write gate remains OFF by default.
- No unrestricted demo order execution is authorized by this runbook.
