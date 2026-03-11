# Phase 11 — Delegation Ledger (Governance Template)

## Delegation map

| Workstream | Owner | Responsibility | Required outputs |
|---|---|---|---|
| Underperformance triage | prism-director | Apply autonomous policy and classify strategy state | UNDERPERFORMANCE_DETECTION.json, CORRECTION_ACTIONS.csv |
| Quarantine review | PRISM-research | Root-cause analysis for quarantined strategies | ROOT_CAUSE_NOTE.md |
| Demotion remediation | PRISM-research | Correction candidate + revalidation design | CORRECTION_CANDIDATE_SPEC.md, REVALIDATION_PLAN.md |
| Ranking governance | prism-director | Promote only retained active pool | CORRECTED_STRATEGY_RANKING.csv |
| Audit packaging | prism-director | Emit memo/log/ledger for audit trail | CORRECTION_MEMO.md, CORRECTION_LOG.jsonl, DELEGATION_LEDGER.md |

## Completion rule

Delegated work is not complete until required artifacts are returned and linked in run-level stage11 outputs.
