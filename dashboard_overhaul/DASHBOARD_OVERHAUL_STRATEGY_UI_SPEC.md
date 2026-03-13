# Dashboard Overhaul Strategy UI Specification

## Objective
Provide a governance-faithful strategy status UI using Phase 6 canonical registry data without runtime/system changes.

## Primary Data Source
- `DASHBOARD_OVERHAUL_STRATEGY_REGISTRY_OPERABLE.csv`

## Required Columns (UI contract)
- `strategy_spec_id` (primary row key)
- `operable_now`
- `whitelist_status`
- `placement_eligibility`
- `retired_flag`
- `quarantined_flag`
- `research_only_flag`
- `unknown_status_flags`
- `status_notes`

## Badge Rules
1. **Operable badge**
   - Show `OPERABLE` (green) when `operable_now=TRUE` and `research_only_flag=FALSE`.
2. **Research-only badge**
   - Show `RESEARCH ONLY` (purple/gray) when `research_only_flag=TRUE`.
3. **Unknown governance badge**
   - Show `UNKNOWN FLAGS` (amber) when `unknown_status_flags` non-empty.
4. **Restricted posture badge**
   - Show `RESTRICTED GO` when `placement_eligibility=ELIGIBLE_MONITORED_RESTRICTED_GO`.

## Table Behaviors
- Default filter: `operable_now=TRUE`.
- Secondary filter chips:
  - Whitelisted only
  - Research only
  - Unknown retired/quarantined
- Tooltips must display raw governance notes from `status_notes`.

## Guardrails (must enforce)
- Never render an unconditional "Production Ready" label.
- Never coerce `UNKNOWN` retired/quarantine to `FALSE`.
- Keep allowed event context visible (hover or expandable cell).

## Suggested Panels
1. **Operable Chain Grid** (all strategy rows)
2. **Family Posture Summary** (group by allowed market context)
3. **Governance Exceptions** (unknown flags + research-only records)

## Error Handling
- If source CSV missing: show blocking banner "Canonical operability artifact missing".
- If required columns missing: fail closed and mark panel invalid.
