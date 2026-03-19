# PHASE23_DELEGATION_LEDGER

## Purpose
Track who may perform Phase 23 paper-packet actions and who must approve higher-risk transitions.

## Delegated paper-mode functions
| Function | Delegated Role | Allowed Without User Live Approval? | Notes |
|---|---|---|---|
| Evidence index maintenance | Documentation / Audit delegate | Yes | Must keep canonical paths intact. |
| Registry refresh (paper labels only) | Strategy governance delegate | Yes | Cannot convert any row to live-authorized. |
| No-overclaim verification | Governance delegate | Yes | Must block any unsupported claim expansion. |
| Residual risk updates | Risk delegate | Yes | May update risk levels, not grant live permission. |

## Non-delegable decisions
| Decision | Authority |
|---|---|
| Any live pilot activation | User (explicit written approval required) |
| Any live trade placement authorization | User + updated signoff matrix |
| Any scope expansion beyond whitelist | User with explicit scope statement |

## Delegation guardrail
Delegation in Phase 23 is **paper-operations only**. Delegates may prepare, validate, and recommend; they may not authorize live execution.

## 2026-03-19 interpretation addendum
- Added explicit interpretation authority artifact: `PHASE23_SIGNOFF_INTERPRETATION_NOTE.md`.
- Signoff matrix notes updated to preserve caveat semantics and prevent live-authorization misread.
