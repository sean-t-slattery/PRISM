# PHASE24_APPROVAL_REQUIRED_BANNER_SPEC

## Banner Text (required)
`PHASE 24 PRE-APPROVAL ONLY — LIVE TRADING NOT AUTHORIZED`

## Placement
- Top of operator dashboard
- Top of approval form
- Included in exported decision JSON/Markdown summaries

## Style
- Color: high-contrast warning palette (amber/red)
- Prefix icon: warning/lock symbol
- Must persist for full session in restricted pilot mode

## Behavioral Requirements
- Cannot be dismissed when `approval_required=true`.
- If banner render fails, decision handling must fail closed to NO-GO.
- Banner state must be auditable in logs.
