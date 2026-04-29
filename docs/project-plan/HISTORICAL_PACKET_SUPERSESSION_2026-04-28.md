# Historical Packet Supersession — 2026-04-28

## Purpose
Collapse/demote historical PRISM packets that preserved old blocker states in present-tense language.

This file does **not** replace the active truth layer. It exists only to make clear which older packets are chronology, not current blocker authority.

## Authority hierarchy preserved
1. `docs/project-plan/STATUS_BOARD.md` — active current-truth board.
2. `docs/project-plan/VERIFICATION_MATRIX.md` — command-to-artifact verification authority.
3. `docs/project-plan/PERSISTENCE_CONTENTION_CHECKLIST.md` — Phase 19 state/restart/contention detail surface.
4. Historical packets below — retained evidence/chronicling only; must not override 1-3.

## Demoted historical packets
| File | Historical stale/current-blocker language demoted | Current interpretation |
|---|---|---|
| `PRISM_OVERHAUL_FOLLOWUP_FINAL_DECISION.md` | missing-auth and remote-push blockers from the 2026-03 follow-up runtime | Historical run-local decision only |
| `PRISM_OVERHAUL_FOLLOWUP_FINAL_VALIDATION_PACKET.md` | stronger classification blocked by auth and remote push constraints | Historical packet only |
| `PRISM_OVERHAUL_COMPLETION_FINAL_VALIDATION_PACKET.md` | empirical demo/auth and remote landing blockers | Historical completion-pass evidence only |
| `PRISM_OVERHAUL_FINAL_RETEST_RESULTS.md` | bounded demo execution blocked by auth unavailability | Historical retest outcome only |
| `PRISM_OVERHAUL_REPO_STATE_RESOLUTION_NOTE.md` | local divergence and SSH push blocker | Historical repo-state incident only; current sync requires fresh `git` output |
| `docs/project-plan/CHAIRMAN_STANDUP_PLAN_2026-04-08.md` | old push, file-permission, and write-path-audit blockers in execution log | Historical stand-up chronology only |

## Superseded blocker assertions
These statements are no longer current blockers unless reproduced by fresh commands:
- remote push blocked by SSH/public-key permission;
- status-control files unreadable as `root:root` / `0600`;
- write-path audit failing on the legacy demo-write wrapper;
- Phase 19/state-hardening unavailable or merely planned;
- authenticated production read-only proof absent as a current verification row.

## Current replacement surface
As of the current truth layer:
- Phase 19 state-hardening is represented by fresh PASS evidence in `STATUS_BOARD.md`, `VERIFICATION_MATRIX.md`, and `PERSISTENCE_CONTENTION_CHECKLIST.md`.
- authenticated production read-only proof is represented as a bounded PASS row in `VERIFICATION_MATRIX.md`.
- demo-write authority remains narrow because the legacy wrapper routes through `scripts/run_prism_driven_demo_validation.py` and the write-path audit passes.
- live/write authority is **not** widened by any of this cleanup.
