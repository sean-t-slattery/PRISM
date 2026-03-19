# KALSHI_DEMO_FINAL_DECISION

## Classification
`NOT_YET_READY_FOR_KALSHI_DEMO_INTEGRATION`

## Why
- Auth/signing implementation is now explicit and tested at unit level.
- Demo read-only market endpoints are reachable.
- But authenticated account-safe endpoint check (`/portfolio/balance`) returned 401 with supplied credentials, so authenticated connectivity is not solid.

## What passed
- Demo/prod boundary hardening in scripts and connector.
- Secret-handling path with git-ignore protections.
- Gated write path prepared and OFF by default.

## What blocks upgrade to ready status
- Resolve demo credential binding so signed account endpoint succeeds.

## Boundary
No production integration or production order permission is implied.
