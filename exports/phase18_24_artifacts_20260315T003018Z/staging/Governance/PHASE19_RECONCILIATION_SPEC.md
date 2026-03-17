# PHASE19_RECONCILIATION_SPEC.md

## Scope
Reconciliation validates internal and external consistency across journals, cash, and positions.

## Cadence
- Mandatory on startup after unclean shutdown
- Mandatory end-of-session
- Optional periodic intraday (recommended every 5 minutes in paper)

## Reconciliation keys
All reconciliation records must include:
- `recon_id`, `run_id`, `session_id`, `process_epoch`
- `tenant_id`, `environment`
- `as_of_ts`
- `recon_scope` (`internal_only`, `internal_external`)
- `status` (`pass`, `warn`, `fail`)

## Check set
1. **Journal continuity**
   - no missing `event_seq`
   - monotonic `commit_ts`
2. **Idempotency integrity**
   - no idempotency key collisions with payload mismatch
   - no duplicate `source_event_id`
3. **Cash integrity**
   - fold(cash deltas) == cash snapshot totals
   - currency partitions reconcile independently
4. **Position integrity**
   - fold(position deltas) == position snapshot quantities/costs
   - no impossible sign flips without corresponding close/open events
5. **Cross-ledger parity**
   - fill notional/fees reflected in both trade journal and cash ledger
   - fill quantities reflected in position book
6. **External parity** (if source present)
   - exchange order/fill set equals local canonical set under same `as_of_ts` watermark

## Tolerance policy
- Quantity tolerance: exact match (0 drift) for discrete contracts
- Cash tolerance: <= 0.0001 USD absolute
- Timestamp skew tolerance: <= 2 seconds for ingest vs external receipt

## Failure handling
- `fail` => set `recovery_status = reconcile_required`; block new orders
- `warn` => allow orders only if warning category is non-accounting and acknowledged
- `pass` => advance `last_reconciled_as_of_ts`

## Reconciliation artifact schema (`reconciliation_runs`)
- metadata: ids, scope, window start/end, actor
- summary counts: rows scanned, mismatches, duplicates detected
- mismatch details JSON: per check, per instrument/order
- remediation pointer: correction event ids or incident id
- `created_ts`, `completed_ts`
