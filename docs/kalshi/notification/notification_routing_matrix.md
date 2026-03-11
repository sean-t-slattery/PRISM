# Notification Decision Routing Matrix

**Task:** KALSHI_RUN_001 (governance contradiction repair)  
**Agent:** Kalshi Notification Agent  
**Purpose:** Resolve routing contradiction with `EMAIL_REPORT_VALIDATION_LAYER` and enforce safe notification behavior for `FULL_ANALYTIC`, `HEARTBEAT`, and `ANOMALY`.

## Routing Policy Baseline
- **Primary internal reporting route:** `prism-director`
- **Mandatory gate:** `EMAIL_REPORT_VALIDATION_LAYER`
- **Safety default:** deny by default for unmapped states/classes
- **Outbound external sends:** **disabled by default**; only possible with explicit director authorization for send action

## Decision Matrix

| Class | Trigger/Intent | Validation Layer Result | Route Decision | Allowed/Blocked | Destination | Constraints/Notes |
|---|---|---|---|---|---|---|
| FULL_ANALYTIC | Full workflow analytic summary with meaningful update | `PASS` | ROUTE_INTERNAL | **ALLOWED** | `prism-director` | Allowed only when full validation set passes. Include validation evidence. |
| FULL_ANALYTIC | Full workflow analytic summary | `FAIL` | DO_NOT_ROUTE | **BLOCKED** | None | Full analytic output blocked on any validation failure. |
| FULL_ANALYTIC | Full workflow analytic summary | `ERROR`/`UNKNOWN` | DO_NOT_ROUTE | **BLOCKED** | None | Treat as failed/indeterminate validation. |
| HEARTBEAT | No meaningful analytic update **or** structural/informational non-analytic status | `PASS` | ROUTE_INTERNAL | **ALLOWED** | `prism-director` | Heartbeat is non-analytic status path; must not present analytic claims. |
| HEARTBEAT | No meaningful analytic update **or** structural/informational non-analytic status | `FAIL` | DO_NOT_ROUTE | **BLOCKED** | None | Validation failure blocks routed heartbeat artifact. |
| HEARTBEAT | No meaningful analytic update **or** structural/informational non-analytic status | `ERROR`/`UNKNOWN` | DO_NOT_ROUTE | **BLOCKED** | None | Default deny on indeterminate validation. |
| ANOMALY | Validation-failure condition (`data`, `stat`, or `math` failure) | `FAIL` | ROUTE_INTERNAL_ALERT | **ALLOWED (INTERNAL ONLY)** | `prism-director` | Required anomaly alert path on validation fail. No external send by default. |
| ANOMALY | Anomaly alert/report with successful validation context | `PASS` | ROUTE_INTERNAL | **ALLOWED** | `prism-director` | Include evidence and uncertainty bounds. |
| ANOMALY | Anomaly alert/report | `ERROR`/`UNKNOWN` | ROUTE_INTERNAL_ALERT | **ALLOWED (INTERNAL ONLY)** | `prism-director` | Internal escalation for validation execution uncertainty. No external send. |

## Enforcement Statement
1. `FULL_ANALYTIC` may route only on full validation `PASS`.
2. `HEARTBEAT` is permitted only for non-analytic/structural status contexts (no meaningful analytic update) and must not be used to bypass analytic gating.
3. `ANOMALY` must have an internal alert route for validation failures (data/stat/math) and indeterminate validation states.
4. External outbound delivery remains **blocked by default** unless a director-approved send action explicitly authorizes it.
5. Any unmapped class/state remains blocked (`deny_by_default`).
