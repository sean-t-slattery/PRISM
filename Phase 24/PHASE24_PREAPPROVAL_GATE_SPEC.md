# PHASE24_PREAPPROVAL_GATE_SPEC

## Objective
Define a fail-closed governance gate for **restricted live-pilot pre-approval only**.

## Scope Boundary
- In scope: pre-approval evidence checks, GO/NO-GO recommendation, blockers register.
- Out of scope: trade authorization, order placement, production enablement.

## Decision Contract
- Output: `GO` or `NO-GO`.
- Default behavior: **NO-GO** if any required input is missing or malformed.
- Explicit policy requirement: `approval_required=true` must be present and true.
- `GO` means "pre-approval package is complete," not "live trading authorized."

## Required Inputs
- approver identity and signed decision
- restricted mode confirmation
- risk limits (capital cap, daily loss limit)
- operational readiness (kill-switch test, monitoring heartbeat, runbook acknowledgment)
- incident status and data freshness
- compliance signoff
- blocking conditions count

## Controls
- Blocking rules are evaluated individually and logged with reason strings.
- All outputs include disclaimer text prohibiting over-interpretation.
- Missing key handling is fail-closed and traceable.

## Artifacts
- Rule catalog: `PHASE24_LIVE_PILOT_GATING_RULES.csv`
- Blocking register: `PHASE24_BLOCKING_CONDITIONS_REGISTER.csv`
- Checker: `scripts/phase24/check_preapproval_gate.py`
- Demo outputs: `runs/phase24_preapproval/fixture-demo/`


## GO semantics bound
- `GO` means only that the **pre-approval package** is complete for restricted pilot review.
- `GO` does **not** grant live routing/trade authorization.
- Explicit user approval is still required before any live action.
- Interpretation reference: `PHASE22_CANONICAL_INTERPRETATION_NOTE.md` and `Phase 23/PHASE23_SIGNOFF_INTERPRETATION_NOTE.md`.
