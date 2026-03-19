# PHASE19_MULTIPROCESS_CONTENTION_SPEC

## Objective
Provide true multiprocess contention evidence for Phase19 persistence path correctness.

## Harness
- `scripts/phase19/run_phase19_multiprocess_contention.py`

## Concurrency model
- Uses Python multiprocessing with independent processes contending over shared state directory.
- Critical mutations are serialized via interprocess file lock in `StateStore.interprocess_lock`.

## Required scenario families
1. Simultaneous writes to overlapping state targets.
2. Lock race with timeout/retry behavior.
3. Duplicate replay pressure under contention.
4. Malformed fill rejection under contention.
5. Crash/restart partial-write with recovery replay.

## Invariant set
- Reconciliation status must be PASS.
- Ledger cash must match serial ground-truth expectation from unique fill IDs.
- Fill count must match unique ID count after dedupe.

## Out-of-scope
- Distributed filesystem semantics across hosts.
- Exchange-side ACK/fill sequencing behavior.
