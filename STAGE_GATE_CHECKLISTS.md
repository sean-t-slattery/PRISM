# STAGE_GATE_CHECKLISTS.md

PRISM Research System — Stage Gate Checklists
Last Updated: 2026-03-07

---

# 1. Purpose

STAGE_GATE_CHECKLISTS.md defines the go / no-go criteria for every major stage in the PRISM workflow.

This file exists so that:

- prism-director can make stage decisions consistently
- agents know what “done” actually means
- workflows do not advance on vague judgment
- failed stages route cleanly to the right repair point

This file is the operational decision layer on top of WORKFLOW_DAG.md.

---

# 2. Core Rule

A stage is not complete because work was attempted.

A stage is complete only when:

1. required inputs existed
2. required outputs were produced
3. validation checks passed
4. prism-director marked the stage complete

---

# 3. Director Control Policy

prism-director is the only agent allowed to:

- declare a stage open
- declare a stage blocked
- declare a stage complete
- send a stage backward for repair
- unlock downstream stages

All other agents may only report:

- ready
- blocked
- failed
- needs review
- complete pending director approval

---

# 4. Stage Status Vocabulary

Each stage should be assigned one of the following statuses by the director:

- NOT_STARTED
- READY
- IN_PROGRESS
- BLOCKED
- REVIEW_REQUIRED
- PASSED
- FAILED
- ROLLED_BACK

Recommended meaning:

- READY: dependencies satisfied, can begin
- IN_PROGRESS: currently being worked
- BLOCKED: missing dependency or infrastructure
- REVIEW_REQUIRED: outputs exist but gate decision not finalized
- PASSED: stage complete and approved
- FAILED: stage produced unacceptable outputs
- ROLLED_BACK: downstream work invalidated; return upstream

---

# 5. Global Pre-Flight Checklist

Before any stage begins, prism-director should confirm:

## G0.1 Memory and control files loaded

- [ ] MEMORY.md read
- [ ] MEMORY_ARCHITECTURE.md read
- [ ] SYSTEM_STATE.md read
- [ ] AGENT_REGISTRY.md read
- [ ] WORKFLOW_DAG.md read

## G0.2 Ownership clear

- [ ] stage owner identified
- [ ] supporting agents identified
- [ ] no conflicting ownership

## G0.3 Dependencies satisfied

- [ ] upstream stage outputs exist
- [ ] upstream stage status is PASSED
- [ ] no unresolved blockers remain

## G0.4 System state valid

- [ ] required infrastructure available
- [ ] required files accessible
- [ ] no stale rollback condition active

If any item above fails, the stage should not open.

---

# 6. Research / Validation Stage Gates

## R0 — Governance / Canonical State

### Go checklist

- [ ] canonical paper identified
- [ ] theory appendix identified
- [ ] audit standards identified
- [ ] experiment definitions identified
- [ ] tier dependency rules identified
- [ ] no ambiguity about source of truth

### Pass checklist

- [ ] canonical scope documented
- [ ] experiment map frozen
- [ ] audit criteria aligned with theory claims
- [ ] director confirms no unresolved governance conflict

### Fail conditions

- [ ] multiple competing sources of truth
- [ ] experiment definitions not aligned with theory
- [ ] audit semantics unclear
- [ ] required governance docs missing

### Rollback target if failed

- no upstream rollback; resolve locally in R0

---

## R1 — Core Model Implementation

### Go checklist

- [ ] R0 passed
- [ ] model scope fixed
- [ ] implementation contract available
- [ ] owner agent assigned

### Pass checklist

- [ ] prior code implemented
- [ ] likelihood code implemented
- [ ] posterior code implemented
- [ ] correction layers implemented
- [ ] metrics pipeline implemented
- [ ] code sufficiently stable for synthetic experiments
- [ ] no critical missing phase component

### Fail conditions

- [ ] missing core phase logic
- [ ] unstable execution
- [ ] output interfaces inconsistent
- [ ] corrections not operational
- [ ] experiment pipeline cannot call model reliably

### Rollback target if failed

- remain in R1

---

## R2 — Synthetic Market Generation

### Go checklist

- [ ] R1 passed
- [ ] experiment configs available
- [ ] trader assumptions specified
- [ ] scenario definitions specified
- [ ] deterministic seed policy specified

### Pass checklist

- [ ] synthetic transaction streams generated
- [ ] market trajectories generated
- [ ] ground truth values generated
- [ ] scenario metadata written
- [ ] all required scenarios covered
- [ ] outputs are consumable by experiment-agent

### Fail conditions

- [ ] missing scenarios
- [ ] malformed outputs
- [ ] no ground-truth linkage
- [ ] non-deterministic behavior without authorization
- [ ] generator outputs incompatible with experiment pipeline

### Rollback target if failed

- remain in R2
- if failure caused by implementation defect, return to R1

---

## R3 — Experiment Execution

### Go checklist

- [ ] R2 passed
- [ ] configs valid
- [ ] seeds fixed
- [ ] baselines defined
- [ ] output paths defined

### Pass checklist

- [ ] metrics_aggregated.csv exists
- [ ] tests.csv exists
- [ ] summary.json exists
- [ ] reliability_<model>.csv exists
- [ ] runs completed for all required scenarios
- [ ] outputs are readable and non-empty
- [ ] paired test design respected
- [ ] run metadata captured

### Fail conditions

- [ ] missing artifacts
- [ ] corrupted artifacts
- [ ] incomplete scenario coverage
- [ ] seed mismatch
- [ ] baseline omission
- [ ] run crashes or silent truncation

### Rollback target if failed

- usually R3
- if caused by bad synthetic data, return to R2
- if caused by model breakage, return to R1

---

## R4 — Audit Validation

### Go checklist

- [ ] R3 passed
- [ ] experiment artifacts present
- [ ] audit rules loaded
- [ ] claim-to-metric mapping known

### Pass checklist

- [ ] audit.json exists
- [ ] calibration interpretability checked
- [ ] coverage reviewed
- [ ] effect sizes reviewed
- [ ] multiple-comparison handling checked
- [ ] reproducibility information present
- [ ] results explicitly classified as:
  - [ ] passed
  - [ ] failed
  - [ ] smoke-level / not yet empirically validated

### Fail conditions

- [ ] no audit artifact
- [ ] calibration gates unresolved
- [ ] reproducibility missing
- [ ] claim semantics mismatch
- [ ] unsupported positive claim in summary layer

### Rollback target if failed

- R3 if execution artifacts are inadequate
- R2 if scenario generation is inadequate
- R1 if model or metric logic is inadequate

---

## R5 — Paper / Reporting Artifacts

### Go checklist

- [ ] R4 passed or explicitly marked reportable at limited scope
- [ ] approved outputs available
- [ ] figures and tables sourced from audited artifacts

### Pass checklist

- [ ] figures produced
- [ ] tables produced
- [ ] wording consistent with audit status
- [ ] no overclaiming
- [ ] synthetic-only limitations stated where needed
- [ ] report text aligns with actual results

### Fail conditions

- [ ] claim exceeds audit support
- [ ] unaudited result reported as validated
- [ ] figures inconsistent with artifacts
- [ ] limitations omitted

### Rollback target if failed

- R5 for wording / artifact correction
- R4 if audit interpretation is disputed

---

## R6 — Tier Completion Review

### Go checklist

- [ ] relevant research stages passed
- [ ] tier experiment set complete
- [ ] audit results available for all required experiments

### Pass checklist

- [ ] every required experiment in the tier reviewed
- [ ] dependency rules respected
- [ ] tier status explicitly assigned:
  - [ ] complete
  - [ ] incomplete
  - [ ] smoke-level only
- [ ] SYSTEM_STATE.md updated
- [ ] downstream tier decision made

### Fail conditions

- [ ] required experiment missing
- [ ] required experiment unaudited
- [ ] tier marked complete prematurely
- [ ] dependency rule violation

### Rollback target if failed

- return to missing or failed experiment stage

---

# 7. Tier-Specific Checklists

## Tier A — Mechanism Validation

### Go checklist

- [ ] A1 defined
- [ ] A2 defined
- [ ] A3 defined
- [ ] outputs mapped to theory/mechanism claims

### Pass checklist

- [ ] A1 reviewed
- [ ] A2 reviewed
- [ ] A3 reviewed
- [ ] no required Tier A experiment missing
- [ ] director confirms Tier A status

### No-go triggers

- [ ] any Tier A experiment absent
- [ ] any Tier A audit unresolved
- [ ] only smoke runs exist but tier is being treated as validated

---

## Tier B — Theoretical Consequence Validation

### Go checklist

- [ ] Tier A passed at required standard
- [ ] B1–B5 defined
- [ ] theorem-to-metric mapping known

### Pass checklist

- [ ] B1 reviewed
- [ ] B2 reviewed
- [ ] B3 reviewed
- [ ] B4 reviewed
- [ ] B5 reviewed
- [ ] Tier B claims not made beyond evidence

### No-go triggers

- [ ] Tier A incomplete
- [ ] theorem-linked experiments missing
- [ ] theorem claim unsupported by audit

---

## Tier C — Stress / Falsification

### Go checklist

- [ ] Tier A and B sufficiently mature
- [ ] failure-mode experiments defined

### Pass checklist

- [ ] failure boundaries documented
- [ ] degradation behavior documented
- [ ] no selective omission of bad regimes

### No-go triggers

- [ ] stress tests skipped for convenience
- [ ] only positive cases documented
- [ ] failure atlas absent

---

## Tier D — Reproducibility / Publication Artifacts

### Go checklist

- [ ] Tier A–C outputs exist
- [ ] registry infrastructure ready

### Pass checklist

- [ ] scenario registry exists
- [ ] figure factory exists
- [ ] table factory exists
- [ ] repro checkpoints exist
- [ ] failure atlas exists

### No-go triggers

- [ ] claims cannot be reproduced
- [ ] figure/table generation not deterministic
- [ ] scenario definitions fragmented across files

---

# 8. Market / Trading Stage Gates

## M0 — External Integration Readiness

### Go checklist

- [ ] gateway/container reachable
- [ ] external services identified
- [ ] access credentials / sessions valid where needed

### Pass checklist

- [ ] Kalshi status confirmed
- [ ] Databento status confirmed
- [ ] email status confirmed
- [ ] known limitations documented
- [ ] director confirms readiness summary

### Fail conditions

- [ ] integration unreachable
- [ ] service ambiguity
- [ ] no known-limitations summary
- [ ] external system partially broken but treated as ready

### Rollback target if failed

- remain in M0

---

## M1 — Market Data Ingestion

### Go checklist

- [ ] M0 passed
- [ ] source schemas known
- [ ] ingestion owner assigned

### Pass checklist

- [ ] data collected
- [ ] data normalized
- [ ] schema checked
- [ ] ingestion logs written
- [ ] outputs analysis-ready

### Fail conditions

- [ ] malformed data
- [ ] missing fields
- [ ] schema drift unhandled
- [ ] logging absent

### Rollback target if failed

- remain in M1
- if source issues, return to M0 readiness review

---

## M2 — Market Monitoring

### Go checklist

- [ ] M1 passed
- [ ] active contract universe defined
- [ ] monitoring cadence defined

### Pass checklist

- [ ] contract snapshots captured
- [ ] price histories captured
- [ ] volume/liquidity snapshots captured
- [ ] monitoring outputs reproducible

### Fail conditions

- [ ] incomplete contract coverage
- [ ] unstable monitoring outputs
- [ ] price or liquidity fields missing
- [ ] snapshots not timestamped clearly

### Rollback target if failed

- M2
- or M1 if ingestion is root cause

---

## M3 — Posterior Extraction / Comparison

### Go checklist

- [ ] M2 passed
- [ ] comparable event definitions established
- [ ] posterior output interface ready

### Pass checklist

- [ ] posterior vs market comparison tables produced
- [ ] spread measures produced
- [ ] signal candidates produced
- [ ] methodology reproducible
- [ ] market state tied to each comparison

### Fail conditions

- [ ] event mismatch
- [ ] irreproducible signals
- [ ] posterior/market timestamps not aligned
- [ ] comparisons depend on hidden assumptions

### Rollback target if failed

- M3
- or M2 if market state capture is root cause
- or R1/R5 if posterior export logic is broken

---

## M4 — Trading Strategy Construction

### Go checklist

- [ ] M3 passed
- [ ] signal logic explicit
- [ ] market constraints known
- [ ] execution assumptions stated

### Pass checklist

- [ ] entry rules defined
- [ ] exit rules defined
- [ ] sizing rules defined
- [ ] risk controls defined
- [ ] strategy can be backtested exactly as written

### Fail conditions

- [ ] vague strategy logic
- [ ] missing risk rules
- [ ] discretionary rules hidden in narrative
- [ ] cannot translate to backtest

### Rollback target if failed

- M4
- or M3 if the signals themselves are unstable

---

## M5 — Backtesting

### Go checklist

- [ ] M4 passed
- [ ] historical signal data available
- [ ] pricing history available
- [ ] evaluation metrics specified

### Pass checklist

- [ ] return summaries produced
- [ ] drawdown statistics produced
- [ ] hit-rate or analogous diagnostics produced
- [ ] risk-adjusted performance produced
- [ ] caveats documented
- [ ] backtest reproducible

### Fail conditions

- [ ] backtest not reproducible
- [ ] signal leakage
- [ ] incomplete risk reporting
- [ ] optimistic assumptions undocumented

### Rollback target if failed

- M5
- or M4 if strategy design is the root issue
- or M3 if signal formation is flawed

---

## M6 — Trading Playbook

### Go checklist

- [ ] M5 passed
- [ ] strategy research mature enough to summarize
- [ ] limitations known

### Pass checklist

- [ ] methods documented
- [ ] alpha rationale documented
- [ ] execution logic documented
- [ ] monitoring rules documented
- [ ] failure conditions documented
- [ ] no backtest overclaiming

### Fail conditions

- [ ] playbook hides weaknesses
- [ ] methods not replicable
- [ ] performance claims stronger than evidence
- [ ] no risk/failure section

### Rollback target if failed

- M6
- or M5 if performance interpretation is wrong

---

# 9. Merge-Point Gate

## X1 — Real-Market Validation

### Go checklist

- [ ] synthetic validation sufficiently mature
- [ ] real-market data available
- [ ] posterior comparison tooling stable
- [ ] director explicitly authorizes merge-point work

### Pass checklist

- [ ] real-market evaluation reports produced
- [ ] deviations from synthetic assumptions documented
- [ ] limitations updated
- [ ] usefulness of PRISM in real markets assessed honestly

### Fail conditions

- [ ] real-market work begins before synthetic maturity
- [ ] assumption mismatch ignored
- [ ] live-market conclusions unsupported

### Rollback target if failed

- M1/M2/M3 for data-side issues
- R6 for synthetic-readiness reassessment

---

# 10. Standard Artifact Checklist

Whenever a stage expects artifacts, the director should verify:

## Artifact presence

- [ ] file exists
- [ ] file non-empty
- [ ] file readable

## Artifact integrity

- [ ] expected columns / fields present
- [ ] timestamps or metadata present where required
- [ ] no obvious truncation/corruption

## Artifact consistency

- [ ] scenario names match config
- [ ] seeds match expected policy
- [ ] model labels consistent across files

If this checklist fails, the stage should not pass.

---

# 11. Director Repair Routing Table

When a stage fails, prism-director should route repair to the earliest likely root cause.

## Failure type → rollback target

- governance ambiguity → R0
- missing / broken model component → R1
- bad synthetic scenarios → R2
- missing run artifacts → R3
- audit gate failure due to missing evidence → R3
- audit gate failure due to poor scenario design → R2
- report overclaiming → R5
- missing tier dependency → R6
- broken integration → M0
- malformed market dataset → M1
- unstable monitoring snapshots → M2
- irreproducible signals → M3
- vague strategy logic → M4
- flawed backtest assumptions → M5

---

# 12. Minimal Director Decision Template

For each stage decision, prism-director should be able to fill in:

Stage:
Owner:
Status requested:
Dependencies satisfied: YES / NO
Required outputs present: YES / NO
Validation checks passed: YES / NO
Decision:
- PASS
- FAIL
- BLOCK
- ROLLBACK
Next destination:
Reason:
State files updated: YES / NO

---

# 13. Final Rule

A downstream stage may only be unlocked when the director can answer yes to all three:

1. Are dependencies satisfied?
2. Are outputs present and valid?
3. Has the correct validation gate passed?

If the answer to any one is no, the stage does not advance.

The controlling authority for every gate decision is:

- **prism-director**
