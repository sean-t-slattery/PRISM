# P3/M0 Temporal-Depth Diagnosis (Prior-Run Failure Mode)

## Scope
This diagnosis isolates **temporal-depth failure only** for the prior run and excludes liquidity, settlement, and strategy-performance issues except where they are downstream consequences of depth failure.

## 1) Quantitative Blockers

1. **Depth requirement missed at market guardrail level (hard fail).**
   - Required snapshots/contract: **>=3**
   - Observed distribution: **{1: 30}**
   - Pass count: **0/30**
   - Evidence: TEMPORAL_DEPTH_REPORT reports `required_snapshots_per_contract: 3`, `observed_snapshot_count_distribution: {1: 30}`, and `contracts_meeting_requirement: 0/30`.

2. **Depth requirement missed at signal-alignment level (hard fail).**
   - Required min timestamps/contract: **>=5**
   - Observed: **1**
   - Status: **FAIL**
   - Evidence: M3 alignment readiness explicitly marks min timestamps per contract threshold as failed.

3. **Repeated capture attempts produced no incremental timeseries rows.**
   - Four additional passes were scheduled (>=5s spacing), but no new `(market_ticker, timestamp)` records were produced.
   - Result: `market_history_timeseries.csv` remained single-capture per contract.

4. **Direct modeling impact: Beta-Binomial temporal updates not supportable.**
   - Reports explicitly state there are no multi-record intraday sequences from which to infer persistence/updates.

## 2) Root-Cause Chain (Observed)

1. **Single-capture ingest reality:** targeted snapshot source contains one intraday point per optimized contract.
2. **Backfill/capture retry ineffective:** additional scheduled passes did not create new timestamped rows.
3. **Timeseries depth remains degenerate:** each contract has one timestamp only.
4. **Guardrail failures cascade:**
   - M2/Market temporal guardrail fails (>=3 not met).
   - M4/Signal alignment temporal sufficiency fails (>=5 not met).
5. **Stage verdict remains CONDITIONAL_GO:** depth is operationally checked but quantitatively unmet, blocking progression to meaningful temporal signal validation and posterior time-update behavior.

## 3) Correction Requirements (Must-Haves)

1. **Enforce multi-snapshot ingestion per optimized contract**
   - Minimum required to clear market depth guardrail: **at least 3 strictly increasing timestamps/contract**.
   - Operational target to clear signal-alignment sufficiency: **at least 5 timestamps/contract** (current M3 threshold).

2. **Guarantee row growth between passes**
   - Each additional pass must append new `(market_ticker, timestamp)` tuples (not overwrite/replay same capture state).
   - Add post-pass assertion: delta row count > 0 for optimized universe window.

3. **Align market and posterior windows over same expanded timeline**
   - Posterior generation must run over identical multi-timestamp window to avoid alignment depth failing while coverage passes.

4. **Unify temporal-depth policy thresholds across stages**
   - Current pipeline uses **>=3** (market guardrail) and **>=5** (signal alignment). Keep both only if intentionally tiered; otherwise standardize to prevent ambiguous “pass in one stage / fail in next” outcomes.

## 4) Explicit Citations (File + Line Snippets)

- **[C1] Market guardrail threshold and counts**  
  `/home/node/.openclaw/workspace/kalshi-market/TEMPORAL_DEPTH_REPORT.md:9-12`  
  “`required_snapshots_per_contract`: 3”  
  “`observed_snapshot_count_distribution`: {1: 30}”  
  “`contracts_meeting_requirement`: 0/30”

- **[C2] Single timestamp span + no growth after four extra passes**  
  `/home/node/.openclaw/workspace/kalshi-market/TEMPORAL_DEPTH_REPORT.md:15-17`  
  “contains exactly one intraday observation per optimized contract…”  
  “Four additional targeted snapshot passes… but no further `(market_ticker, timestamp)` rows…”  
  “Without repeated snapshot captures the temporal depth guardrail… cannot be satisfied.”

- **[C3] M2 depth summary and decision**  
  `/home/node/.openclaw/workspace/kalshi-market/M2_MARKET_DEPTH_REPORT.md:11-15,31-32`  
  “Contracts with >=3 snapshots: 0”  
  “snapshots_per_contract: `{1: 30}`”  
  “**CONDITIONAL_GO** … temporal depth requirement … still unmet…”

- **[C4] Stage failure statement (market)**  
  `/home/node/.openclaw/workspace/kalshi-market/STAGE_FAILURE_ANALYSIS.md:3-7`  
  “threshold: >=3 temporal snapshots…”  
  “distribution = `{1: 30}`”  
  “Four additional targeted snapshot passes… no further rows exist…”  
  “current_decision: **CONDITIONAL_GO**”

- **[C5] Signal alignment temporal threshold failure**  
  `/home/node/.openclaw/workspace/kalshi-signal/M3_ALIGNMENT_READINESS_REPORT.md:21-23`  
  “Aligned contracts threshold: >= 30; observed: 30; status: PASS”  
  “Min timestamps/contract threshold: >= 5; observed: 1; status: FAIL”

- **[C6] Signal stage failure framing**  
  `/home/node/.openclaw/workspace/kalshi-signal/STAGE_FAILURE_ANALYSIS.md:7-15`  
  “Required min timestamps per contract: >= 5; observed: 1”  
  “Data appears to contain only a single synchronized snapshot per market_ticker…”  
  “Timeseries guardrail… is not satisfied.”

- **[C7] Program-level guardrail acknowledgement and downstream implication**  
  `/home/node/.openclaw/workspace/prism-director/KALSHI_RUN_002_GUARDRAIL_SUMMARY.md:28-30,42-43`  
  “distribution {1: 30}… guardrail requiring >=3… **FAILED**”  
  “no beta-binomial updates can rely on intraday persistence yet”  
  “guardrail for >=5 timestamps/contract failed (observed=1)” 

## Bottom Line
The prior run’s temporal-depth failure is not a subtle statistical issue; it is a **data-shape deficiency**: one timestamp per contract persisted despite retry passes. Until ingestion reliably produces multi-timestamp trajectories (minimum 3, preferably 5+ per contract for alignment sufficiency), temporal guardrails will remain in CONDITIONAL_GO/FAIL and time-dependent signal validation cannot be considered operationally credible.
