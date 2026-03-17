# PHASE23_SIGNOFF_EVIDENCE_REQUIREMENTS

## Purpose
Define exact evidence artifacts and owner actions required to close each Phase 23 signoff row **without** inferring or fabricating live authorization.

## Hard guardrail (applies to all rows)
- Phase 23 currently supports **paper-mode packet readiness only**.
- **No live trading authorization is granted by any artifact in this file.**
- Live pilot/trade placement stays blocked unless the user issues explicit written approval per `PHASE23_LIVE_PILOT_CONSTRAINTS.md` and all live-gating signoffs are updated.

## Row-by-row requirements

### S23-001 — Packet Compiler
- **Existing in-repo evidence:** `PHASE23_EVIDENCE_INDEX.csv`, packet docs listed in `PHASE23_APPROVAL_GRADE_PACKET.md`.
- **Missing evidence required to close signoff:**
  1. Signed packet completeness attestation (owner name + timestamp).
  2. Checksum/inventory snapshot for packet artifacts.
  3. Path-validation log showing all referenced canonical files resolve.
- **Owner action:** Publish the signed attestation package in-repo and reference it in matrix notes.

### S23-002 — Risk Owner
- **Existing in-repo evidence:** `PHASE23_RESIDUAL_RISK_REGISTER.csv`.
- **Missing evidence required to close signoff:**
  1. Signed residual-risk acceptance memo for paper mode.
  2. Named Risk Owner, date/time, and acceptance scope.
  3. Explicit statement: acceptance does **not** authorize live trading.
- **Owner action:** Perform risk acceptance decision and store signed memo in-repo.

### S23-003 — Governance Owner
- **Existing in-repo evidence:** `PHASE23_OPERATIONAL_BOUNDARY.md`, `PHASE23_NO_OVERCLAIM_REVIEW.md`, `PHASE23_DECISION_TREE.md`.
- **Missing evidence required to close signoff:**
  1. Signed governance compliance attestation.
  2. Explicit confirmation that claims remain paper-only and non-overclaiming.
  3. Any exceptions/conditions logged with disposition.
- **Owner action:** Issue and store signed governance attestation in-repo.

### S23-004 — Operations Owner
- **Existing in-repo evidence:** `PHASE18_PAPER_DESK_RUNBOOK.md`, `PHASE18_AUTOMATION_FAILURE_POLICY.md`, `MONITORED_GO_RUNBOOK.md`.
- **Missing evidence required to close signoff:**
  1. Current-vintage control revalidation output.
  2. Test artifacts for monitored-go auto-block/downgrade behavior.
  3. Signed enforceability statement from Operations Owner.
- **Owner action:** Execute/collect current-vintage validation and publish signed operational attestation.

### S23-005 — User (Final Authority)
- **Existing in-repo evidence:**
  - `PHASE23_USER_SIGNOFF_RECORD.md` (explicit user signoff recorded)
  - `PHASE23_LIVE_PILOT_CONSTRAINTS.md`
  - `PHASE23_APPROVAL_GRADE_PACKET.md`
- **Current status:** Signoff row can be treated as closed for **paper-packet progression**.
- **If live step is ever requested:**
  1. Include required text:
     > "I explicitly approve Phase 23 live-pilot activation for the scoped markets and controls listed in the latest signed packet."
  2. Include scope statement (markets/families/notional caps/stop conditions).
- **Owner action:** none for paper-packet closure; separate explicit live authorization required for any live step.

## Completion rule
A signoff row moves from `Pending` only when its required signoff artifact exists in-repo and contains owner identity, timestamp, and scope language. Existence of supporting technical evidence alone is not equivalent to owner signoff.
