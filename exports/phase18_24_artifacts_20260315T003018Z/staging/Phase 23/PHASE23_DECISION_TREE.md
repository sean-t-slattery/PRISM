# PHASE23_DECISION_TREE

## Start
**Q1:** Is the requested action paper-only?
- **No** → `BLOCK (Live-risk)` → require explicit user live approval text + live signoff cycle.
- **Yes** → go to Q2.

**Q2:** Is there canonical evidence in `PHASE23_EVIDENCE_INDEX.csv` supporting the action scope?
- **No** → `BLOCK (Insufficient evidence)`.
- **Yes** → go to Q3.

**Q3:** Does action stay within restricted whitelist boundary?
- **No** → `BLOCK (Scope drift)`.
- **Yes** → go to Q4.

**Q4:** Any active contradiction/staleness/breach trigger from monitored-go controls?
- **Yes** → `BLOCK or DOWNGRADE to paper diagnostics only`.
- **No** → go to Q5.

**Q5:** Is action asking for live pilot or trade placement?
- **Yes** → `BLOCK by default`; proceed only with explicit user approval and updated signoffs.
- **No** → `ALLOW (Paper-mode only)`.

## Terminal states
- `ALLOW_PAPER_MODE`
- `BLOCK_INSUFFICIENT_EVIDENCE`
- `BLOCK_SCOPE_DRIFT`
- `BLOCK_LIVE_UNAUTHORIZED`
- `BLOCK_TRIGGERED_RISK`
