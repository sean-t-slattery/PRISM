# PHASE15 Provenance Automation Spec

## Required checks per run
- hash lock candidate/market/econ inputs
- assert exactly one canonical lineage index row set
- reject any mixed-lineage or stale-lineage source
- reject fallback-enabled canonical path versions
- require leakage pass and balanced time buckets before trust elevation
