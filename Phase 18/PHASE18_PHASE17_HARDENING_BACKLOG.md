# PHASE18_PHASE17_HARDENING_BACKLOG

Conservative carry-forward hardening items from Phase 17 into scheduled orchestration context.

| backlog_id | item | rationale | status |
|---|---|---|---|
| H17-01 | Enforce canonical wrapper usage (`scripts/run_phase18_paper_desk_cycle.py`) | reduce drift between manual and scheduler path | closed |
| H17-02 | Durable structured logging with checksum marker | support traceability/tamper detection | closed |
| H17-03 | Fail-closed precheck on missing required paths | prevent silent stale/missing-input cycles | closed |
| H17-04 | Cross-phase evidence linkage (18->20->21) | maintain end-to-end auditability | closed |
| H17-05 | Explicit paper-only boundary in proofs | avoid overclaiming/live-trade ambiguity | closed |
| H17-06 | Native cron launcher script/harness in repo | not yet added; cron commands remain documented/proposed | open |
