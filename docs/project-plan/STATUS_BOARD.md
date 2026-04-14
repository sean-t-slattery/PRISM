# PRISM / PRISM-KALSHI Status Board

_Last updated: 2026-04-14 (status-hardening slice: stale-status cleanup / dated verification provenance)_

## Purpose
This file is the current source of record for:
- the active objective,
- the strongest supported current claims,
- the open blockers that still matter, and
- the next five tasks.

It is a status board, **not** a live-authorization packet. Nothing here overrides the repo's paper-only / explicit-approval boundary.

## Active objective
Convert the repo's current "governed readiness" posture into a compact, reproducible status view first, then harden it into command-to-artifact verification. The immediate goal is to reduce document sprawl before adding new readiness language.

## Current operating truth
- PRISM research, synthetic validation, and PRISM-KALSHI workflow code are present and materially implemented.
- The in-scope PRISM-driven trade path is constrained by PRISM decision artifacts rather than spread/depth heuristics alone.
- Shadow-mode and follow-up validation show posterior-driven `TRADE` and `NO_TRADE` outcomes are both represented in the current path.
- Fail-closed behavior is documented for missing posterior, missing `decision_artifact_id`, missing auth, and no-trade execution skip semantics.
- A command-to-artifact verification matrix now exists, and the persistence/contention checklist explicitly distinguishes the one baseline Phase 19 harness last rerun on 2026-04-08 from the three remaining checklist-defined but not freshly rerun state-hardening harnesses.
- Authenticated live read-only proof is still env-gated, the baseline Phase 19 state-reconcile demo last rerun on 2026-04-08 still reports a persisted-state mismatch, and one write-path authority audit still fails.

## Current packet / evidence anchors
| Area | Current reference | Supports | Does **not** support |
|---|---|---|---|
| Follow-up validation packet | [`../../PRISM_OVERHAUL_FOLLOWUP_FINAL_VALIDATION_PACKET.md`](../../PRISM_OVERHAUL_FOLLOWUP_FINAL_VALIDATION_PACKET.md) | Highest honest follow-up classification for current PRISM-authoritative path | Live authorization, real bounded demo completion in this runtime |
| Follow-up final decision | [`../../PRISM_OVERHAUL_FOLLOWUP_FINAL_DECISION.md`](../../PRISM_OVERHAUL_FOLLOWUP_FINAL_DECISION.md) | Explicit conservative decision state and why stronger classification was withheld | Any claim that auth/push blockers are resolved |
| Fail-closed evidence | [`../../PRISM_FAIL_CLOSED_ENFORCEMENT_RESULTS.md`](../../PRISM_FAIL_CLOSED_ENFORCEMENT_RESULTS.md) | Negative-path enforcement for missing posterior / artifact id / auth | Persistence or contention robustness |
| Shadow-mode follow-up | [`../../PRISM_SHADOW_MODE_FOLLOWUP_VALIDATION.md`](../../PRISM_SHADOW_MODE_FOLLOWUP_VALIDATION.md) | Posterior-driven decision traces remain active in follow-up shadow validation | Real exchange-side write proof |
| Launch-path surface audit | [`../../PRISM_OVERHAUL_REMAINING_LAUNCH_PATH_AUDIT.md`](../../PRISM_OVERHAUL_REMAINING_LAUNCH_PATH_AUDIT.md) | Current launch-capable surface and where authority is enforced | End-to-end operational sufficiency by itself |
| Workflow reference | [`../LIVE_KALSHI_WORKFLOW.md`](../LIVE_KALSHI_WORKFLOW.md) | Current mock-first / read-only workflow surface and artifacts | Final readiness adjudication |
| Verification matrix | [`./VERIFICATION_MATRIX.md`](./VERIFICATION_MATRIX.md) | Exact command -> artifact -> pass-rule mapping for key readiness-adjacent claims | Authenticated live proof, persistence/contention completeness, or write-path blocker resolution by itself |

## Open blockers / caveats
1. **Evidence-depth gap:** longer-horizon paper-mode evidence is still thinner than the governance language around it.
2. **State-hardening gap:** the baseline Phase 19 state-reconcile harness last rerun on 2026-04-08 emitted `runs/phase19_state/` artifacts but failed reconciliation on `reported.unrealized_pnl` drift (`expected 0.7`, `actual 0.35`); the validation-scenario pack, adversarial-scenario pack, and true multiprocess-contention harness are explicitly surfaced as checklist-defined but still need fresh executed evidence in the current verification surface.
3. **Write-path authority gap:** `tests.test_prism_execution_bypass_audit` currently flags `scripts/kalshi/run_demo_write_validation.py` as an unexpected `create_order` call site.
4. **Packet-sprawl gap:** historical readiness and decision packets remain numerous; this board points to the current branch of work but does not yet archive or supersede all older narratives.
5. **Authorization boundary:** nothing in this board, the verification matrix, or linked packets constitutes live-trading permission.

## Next 5 tasks
| Priority | Task | Intended output |
|---|---|---|
| 1 | Diagnose and fix the Phase 19 baseline reconcile mismatch on `reported.unrealized_pnl` | A rerun of `run_phase19_state_reconcile.py` with `status = PASS` and `mismatch_count = 0` |
| 2 | Execute the remaining `docs/project-plan/PERSISTENCE_CONTENTION_CHECKLIST.md` harnesses from a clean writable state root | Fresh artifact-backed restart / lock / corruption evidence beyond the baseline demo |
| 3 | Resolve or explicitly re-scope the `create_order` call in `scripts/kalshi/run_demo_write_validation.py` | A passing write-path authority audit or a documented scope exception |
| 4 | Add authenticated read-only live probe evidence or preserve the row as explicitly env-gated | Fresh artifact-backed live read-only run note with caveats intact |
| 5 | Collapse "current packet / blockers" language in top-level docs around this board | README + workflow docs point to one status source instead of multiple implied packets |

## Where to look first
- Stand-up execution plan: [`CHAIRMAN_STANDUP_PLAN_2026-04-08.md`](./CHAIRMAN_STANDUP_PLAN_2026-04-08.md)
- Current workflow surface: [`../LIVE_KALSHI_WORKFLOW.md`](../LIVE_KALSHI_WORKFLOW.md)
- Persistence/contention checklist: [`./PERSISTENCE_CONTENTION_CHECKLIST.md`](./PERSISTENCE_CONTENTION_CHECKLIST.md)
- Verification matrix: [`./VERIFICATION_MATRIX.md`](./VERIFICATION_MATRIX.md)
- Current conservative decision: [`../../PRISM_OVERHAUL_FOLLOWUP_FINAL_DECISION.md`](../../PRISM_OVERHAUL_FOLLOWUP_FINAL_DECISION.md)
- Fail-closed evidence: [`../../PRISM_FAIL_CLOSED_ENFORCEMENT_RESULTS.md`](../../PRISM_FAIL_CLOSED_ENFORCEMENT_RESULTS.md)

## Repo landing status
- 2026-04-14: `origin/main` is still caught up with the documented status-board and verification-matrix work (`HEAD = origin/main` during this stale-status cleanup slice).
- The earlier push/auth blocker remains historical context, not an active standing blocker.
- If remote sync fails again in a future slice, record it as a fresh operational blocker instead of preserving stale ahead-of-origin language.

## Claim strengthened by this file
The repo now has one explicit file mapping several readiness-adjacent claims to exact commands, expected artifacts, and pass rules instead of leaving that reconstruction to humans.
