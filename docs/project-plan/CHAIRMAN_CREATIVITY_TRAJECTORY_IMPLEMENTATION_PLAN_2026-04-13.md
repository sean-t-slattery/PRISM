# PRISM Implementation Plan from Chairman Creativity/Trajectory Meeting — 2026-04-13

## Plan objective
Convert PRISM from a documentation-forward readiness narrative into an evidence-forward operating system with reproducible confidence, tighter scope, and explicit owner-gated authorization boundaries.

## Planning assumptions
- Repo root: `/repo/prism/PRISM`
- Director can execute autonomous repo/document/test work, but cannot self-approve external risk, budget, credential scope, or production authorization.
- Runtime/session reliability is itself a dependency for delivery.

---

## Priority stack

## P0 (Immediate: today to 7 days)
1. **Install one canonical control surface**
   - Make `docs/project-plan/STATUS_BOARD.md` the only authoritative current-state doc.
   - Add stale-claim cleanup rule and update cadence.
2. **Operationalize verification as gate, not reference**
   - Promote `docs/project-plan/VERIFICATION_MATRIX.md` rows into required pre-claim checks.
   - Add explicit freshness windows per row.
3. **Surface state-hardening as first-class**
   - Add and maintain persistence/contention checklist in project-plan docs.
   - Tie checklist entries to runnable commands and artifacts.
4. **Reduce write-path ambiguity**
   - Resolve/retire non-sanctioned write-capable surfaces.
   - Keep one explicit sanctioned path and audit it continuously.

## P1 (Near-term: week 2 to month 1)
1. **Automate evidence refresh**
   - Scheduled runs for core verification rows.
   - Auto-publish summary artifact index and pass/fail board.
2. **Harden runtime reliability**
   - Add host/session health checks for subordinate responsiveness.
   - Alert when evidence cadence is compromised by runtime blockers.
3. **Create backlog discipline**
   - Convert narrative “next tasks” into owner-tagged work queue with due dates and blockers.

## P2 (Month 2 to year 1)
1. **Build policy-aware decision platform layer**
   - Integrate governance, verification, and runtime controls into one control plane.
2. **Extend to cross-domain operation**
   - Reuse the same evidence/governance primitives for additional strategies/agents.
3. **Prepare controlled pilot framework**
   - Establish measurable entry/exit criteria for bounded live pilots.

---

## Near-term execution sequence (first 10 working blocks)

1. **Block 1:** update status board governance rules (freshness, stale-claim expiry, authority hierarchy).  
2. **Block 2:** update verification matrix with explicit freshness SLAs and required cadence.  
3. **Block 3:** add/refresh persistence-contention checklist and bind to exact commands.  
4. **Block 4:** run and capture baseline verification bundle; publish artifact index.  
5. **Block 5:** reconcile write-path audit and remove residual ambiguity in active path claims.  
6. **Block 6:** add runtime/subagent health monitor checklist to project-plan docs.  
7. **Block 7:** build owner-tagged execution backlog (Now/Next/Later with blockers).  
8. **Block 8:** run evidence refresh again; compare drift vs baseline.  
9. **Block 9:** produce first weekly truth snapshot (what improved, what regressed, what is blocked).  
10. **Block 10:** decision checkpoint with Sean on risk envelope and authorization gating.

---

## Owner assumptions

## Autonomous (Director can do without external approval)
- Documentation consolidation and stale-claim cleanup.
- Verification-matrix hardening and command/artifact mapping improvements.
- Local/mock/fail-closed test execution and reporting.
- Backlog construction, sequencing, and internal status updates.
- Non-destructive reliability/runbook improvements.

## Requires Sean specifically
- Final risk-envelope decisions (what level of live exposure is acceptable).
- Credential/access approvals and secret-handling policy decisions.
- Budget approvals (data/services/infra/pilot capital).
- Any external partnership prioritization (exchange, compliance, operational vendors).
- Final go/no-go authorization for transitions beyond paper-readiness.

---

## External dependencies

1. **Access dependency:** valid API credentials and approved scopes for non-mock verification.
2. **Infrastructure dependency:** stable session/runtime substrate for subordinate agent responsiveness.
3. **Data dependency:** reliable external data feeds for longitudinal proof (not just one-off runs).
4. **Process dependency:** approved policy for stale-claim retirement and cadence enforcement.
5. **Governance dependency:** explicit threshold policy for readiness classification upgrades.

---

## Resource map (need, source, owner)

| Need | Source | Owner to secure | Blocking level |
|---|---|---|---|
| Live/paper data continuity | Vendor feeds / exchange APIs | Sean + platform ops | High |
| Runtime reliability + monitoring | Host/infra platform + observability services | Platform ops (Sean-approved) | High |
| Credentialed access path | Exchange account + secrets vault | Sean + security owner | High |
| Pilot budget envelope | Internal capital allocation | Sean | Medium/High |
| Compliance/ops counterparts | External partnerships | Sean | Medium |
| Verification automation tooling | Internal engineering + CI services | Director + platform ops | Medium |

---

## Concrete success criteria

## By end of today / short term
- Meeting and implementation-plan docs committed.
- One explicit priority sequence accepted.
- Current blockers labeled as host/runtime vs repo-level with no ambiguity.

## By one month / mid term
- Verification refresh cadence active and visible.
- Status board and verification matrix become operational gates, not passive docs.
- At least two full evidence refresh cycles completed with drift comparison.

## By one year / long term
- PRISM operates as a governed decision platform with sustained evidence cadence.
- Authorization decisions are threshold-driven and audit-traceable.
- Multi-agent expansion uses shared governance/evidence primitives.

---

## Risks if this plan is not executed
1. Continued packet sprawl with declining trust in “current truth.”
2. False confidence from stale evidence and manual interpretation.
3. Strategic drift: broad ambition without operational proof depth.
4. Repeated host/runtime disruptions silently degrading delivery.

---

## Immediate next action after this plan
Run a Sean checkpoint on four decisions:
1) risk envelope, 2) access/credentials, 3) budget, 4) pilot authorization criteria.  
Without these, the project can improve internally but cannot responsibly advance beyond conservative paper-readiness claims.