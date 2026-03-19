# PRODUCTION_BOUNDARY_AND_FAIL_CLOSED_SPEC

## Boundary
- production base URL: `https://api.elections.kalshi.com/trade-api/v2`
- demo base URL remains separate
- this pass used production in read-only mode only

## Fail-closed expectation
- no production write path is considered authorized merely by successful auth
- production live writes remain blocked until later-stage readiness and explicit activation gates
