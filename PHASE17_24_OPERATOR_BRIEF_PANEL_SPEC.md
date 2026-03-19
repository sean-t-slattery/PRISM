# PHASE17_24_OPERATOR_BRIEF_PANEL_SPEC

## Panel objective
Provide one always-visible operator summary for Phases 17–24 governance and control state.

## Required fields
- Scheduled cycle health (last run id, status, failure reason)
- Reliability monitor state (WARN/ALERT/SAFE_STOP + action)
- Lifecycle routing state (demoted/quarantined/research queue)
- Phase 22 acceptance mode (`EMULATION_EQUIVALENT_ACCEPTED`)
- Phase 23 signoff completion + caveat flag count
- Phase 24 preapproval decision state (`PREAPPROVAL_ONLY`)
- Persistent boundary banner: `PAPER ONLY — LIVE TRADING NOT AUTHORIZED`

## Semantic guards
- No panel element may infer live authorization.
- GO states must include bounded text: "GO = preapproval package complete only".
