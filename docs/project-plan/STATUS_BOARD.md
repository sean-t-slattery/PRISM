# PRISM / PRISM-KALSHI Status Board

_Last updated: 2026-04-08 (Chairman stand-up slice 1)_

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
- The repo is still stronger on governance framing than on single-file reproducible verification mapping.

## Current packet / evidence anchors
| Area | Current reference | Supports | Does **not** support |
|---|---|---|---|
| Follow-up validation packet | [`../../PRISM_OVERHAUL_FOLLOWUP_FINAL_VALIDATION_PACKET.md`](../../PRISM_OVERHAUL_FOLLOWUP_FINAL_VALIDATION_PACKET.md) | Highest honest follow-up classification for current PRISM-authoritative path | Live authorization, real bounded demo completion in this runtime |
| Follow-up final decision | [`../../PRISM_OVERHAUL_FOLLOWUP_FINAL_DECISION.md`](../../PRISM_OVERHAUL_FOLLOWUP_FINAL_DECISION.md) | Explicit conservative decision state and why stronger classification was withheld | Any claim that auth/push blockers are resolved |
| Fail-closed evidence | [`../../PRISM_FAIL_CLOSED_ENFORCEMENT_RESULTS.md`](../../PRISM_FAIL_CLOSED_ENFORCEMENT_RESULTS.md) | Negative-path enforcement for missing posterior / artifact id / auth | Persistence or contention robustness |
| Shadow-mode follow-up | [`../../PRISM_SHADOW_MODE_FOLLOWUP_VALIDATION.md`](../../PRISM_SHADOW_MODE_FOLLOWUP_VALIDATION.md) | Posterior-driven decision traces remain active in follow-up shadow validation | Real exchange-side write proof |
| Launch-path surface audit | [`../../PRISM_OVERHAUL_REMAINING_LAUNCH_PATH_AUDIT.md`](../../PRISM_OVERHAUL_REMAINING_LAUNCH_PATH_AUDIT.md) | Current launch-capable surface and where authority is enforced | End-to-end operational sufficiency by itself |
| Workflow reference | [`../LIVE_KALSHI_WORKFLOW.md`](../LIVE_KALSHI_WORKFLOW.md) | Current mock-first / read-only workflow surface and artifacts | Final readiness adjudication |

## Open blockers / caveats
1. **Verification gap:** there is still no single matrix mapping each readiness claim to an exact command, expected artifact, and pass rule.
2. **Evidence-depth gap:** longer-horizon paper-mode evidence is still thinner than the governance language around it.
3. **State-hardening gap:** persistence, restart, and multi-process contention validation for PRISM-KALSHI state is not yet surfaced as a first-class current checklist.
4. **Packet-sprawl gap:** historical readiness and decision packets remain numerous; this board points to the current branch of work but does not yet archive or supersede all older narratives.
5. **Authorization boundary:** nothing in this board or linked packets constitutes live-trading permission.

## Next 5 tasks
| Priority | Task | Intended output |
|---|---|---|
| 1 | Add `docs/project-plan/VERIFICATION_MATRIX.md` | Canonical claim -> command -> artifact -> pass-criteria table |
| 2 | Add a PRISM-KALSHI persistence/contention checklist | Current-state checklist for restart, dedupe, lock, and state corruption scenarios |
| 3 | Map the mocked workflow claim to exact commands and artifacts | Reproducible mocked-workflow evidence row(s) for the verification matrix |
| 4 | Map the read-only live probe claim to exact commands and artifacts | Reproducible live-probe evidence row(s) with caveats preserved |
| 5 | Collapse "current packet / blockers" language in top-level docs around this board | README + workflow docs point to one status source instead of multiple implied packets |

## Where to look first
- Stand-up execution plan: [`CHAIRMAN_STANDUP_PLAN_2026-04-08.md`](./CHAIRMAN_STANDUP_PLAN_2026-04-08.md)
- Current workflow surface: [`../LIVE_KALSHI_WORKFLOW.md`](../LIVE_KALSHI_WORKFLOW.md)
- Current conservative decision: [`../../PRISM_OVERHAUL_FOLLOWUP_FINAL_DECISION.md`](../../PRISM_OVERHAUL_FOLLOWUP_FINAL_DECISION.md)
- Fail-closed evidence: [`../../PRISM_FAIL_CLOSED_ENFORCEMENT_RESULTS.md`](../../PRISM_FAIL_CLOSED_ENFORCEMENT_RESULTS.md)

## Repo landing status
- 2026-04-08 01:33 America/Chicago: local `main` was already `ahead 1` of `origin/main` before this slice started.
- 2026-04-08 01:33 America/Chicago: this slice is recorded in the current local `main` commit (`docs: add current project status board`).
- 2026-04-08 01:33 America/Chicago: `git push origin main` failed with `Permission denied (publickey)`.
- Result: the remote was **not** updated in this run; local commits remain ahead of `origin/main` until SSH auth is fixed.

## Claim strengthened by this file
The repo now has one explicit place to read the active objective, current blockers, and next actions without inferring status from scattered packets.
