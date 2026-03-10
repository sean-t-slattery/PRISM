# P3-M2 Execution Plan: Settlement/Outcome Linkage Correction

## Scope
Repair settlement/outcome linkage used by convergence filtering and strategy evaluation, without running production joins yet.

Inputs reviewed:
- `P3_M0_SETTLEMENT_DIAGNOSIS.md`
- `SETTLEMENT_CONVERGENCE_ANALYSIS.md`
- `LOOKAHEAD_BIAS_VALIDATION_REPORT.md`
- `STAGE_GATE_CHECKLISTS.md`

---

## 1) Problem Statement (M2 blocker)
Current evaluation path has a hard linkage failure (0/30 settlement matches in convergence path), while a separate path resolves 21/30. This indicates **non-deterministic or inconsistent join logic between stages**. Outcome labels in strategy evaluation are proxy-derived (`posterior_probability >= 0.5`) instead of realized settlement outcomes.

Result: backtest metrics are not settlement-grounded and cannot pass M5 evidentiary standards.

---

## 2) Deterministic Join Strategy (single canonical mapping)

### 2.1 Canonical entity keys
Define and persist these normalized keys before any join:
1. `canonical_ticker` = uppercase, trimmed `ticker`
2. `canonical_event_ticker` = uppercase, trimmed event ticker (if available)
3. `contract_date_key` = ISO date from contract resolution date (or event date)
4. `market_uid` = deterministic hash of (`canonical_ticker`, `canonical_event_ticker`, `contract_date_key`)

### 2.2 Settlement source priority (strict precedence)
For each market-history/posterior row, resolve settlement metadata using this exact order:
1. **Exact contract key match** on `canonical_ticker`
2. If no match, **event-level fallback** on (`canonical_event_ticker`, `contract_date_key`) with unique candidate requirement
3. If still unresolved, mark `join_status = UNRESOLVED`

No fuzzy matching, no best-effort nearest-time linking.

### 2.3 Ambiguity handling rules
- If fallback returns >1 candidate with conflicting outcomes or timestamps, mark `join_status = AMBIGUOUS` and exclude from PASS-eligible evaluation.
- If duplicate records are exact duplicates (same outcome and settlement time), collapse deterministically by latest ingestion timestamp and mark `join_status = DEDUPED_EXACT`.
- Any conflicting duplicate is `CONFLICT` and fails gate.

### 2.4 Outcome label derivation
Create final label field only from settlement truth:
- `outcome_label_realized` in {0,1}
- derived from official settlement outcome mapping
- proxy label (posterior threshold) retained only as `outcome_label_proxy` for diagnostics and must never feed final performance metrics.

### 2.5 Time linkage for convergence filtering
For each resolved row:
- compute `minutes_to_settlement = settlement_timestamp - posterior_timestamp`
- enforce timestamp parsing in UTC then convert to common analysis timezone only for reporting
- rows with missing timestamps or negative impossible deltas are `INVALID_TIME_LINK` and excluded from guarded metrics

---

## 3) Integrity Checks (must run before backtest recomputation)

## 3.1 Join coverage checks
- `coverage_rate = resolved_rows / total_rows`
- `unresolved_rate = unresolved_rows / total_rows`
- `ambiguous_rate = ambiguous_rows / total_rows`

## 3.2 Uniqueness and conflict checks
- one final settlement outcome per `market_uid`
- one final settlement timestamp per `market_uid`
- count conflicts where same `market_uid` maps to different outcomes/times

## 3.3 Outcome-label integrity checks
- `% rows with realized label present`
- `% rows where final scoring label != realized label source` (must be 0)
- verify proxy and realized labels are stored separately

## 3.4 Temporal integrity checks
- `% rows with valid parsed posterior_timestamp`
- `% rows with valid parsed settlement_timestamp`
- `% rows with non-negative minutes_to_settlement`
- distribution sanity: min/max/median minutes-to-settlement for resolved rows

## 3.5 Stage consistency checks (critical)
Run the same canonical mapper against:
1. convergence dataset path
2. look-ahead validation dataset path
3. strategy evaluation dataset path

Require identical resolution logic and equivalent aggregate linkage outcomes (allowing only dataset-scope differences).

---

## 4) Execution Sequence (no join execution in this step)
1. Freeze canonical schema for keys and `join_status` enum.
2. Implement shared linker module/function used by all three paths (convergence/look-ahead/strategy).
3. Add preflight validator that emits linkage QA report before any downstream metric computation.
4. Add hard stop: if linkage gates fail, mark stage `FAILED` and block M5 claims.
5. After implementation, run a dry QA pass and produce:
   - linkage summary table
   - ambiguity/conflict table
   - outcome-label source audit table

---

## 5) PASS/FAIL Governance Mapping
Per `STAGE_GATE_CHECKLISTS.md`:
- This correction package is an M2/M3 data-interface integrity repair prerequisite for valid M5 backtesting.
- If linkage gates fail, route rollback to M2/M3 depending on root cause:
  - source field/schema issues -> M1/M2
  - event mapping/comparison logic mismatch -> M3
  - strategy scoring still proxy-coupled -> M5 fail with rollback to M3/M4 design

---

## 6) Deliverables for P3-M2 closure
- Canonical join specification implemented once and reused everywhere
- Linkage QA artifact proving gate thresholds
- Strategy evaluation configured to consume `outcome_label_realized` only for final metrics
- Explicit quarantine of proxy-only diagnostics

---

## 7) Non-goals (this package)
- No claim revalidation yet
- No backtest rerun yet
- No threshold relaxation
- No production strategy promotion until gates pass
