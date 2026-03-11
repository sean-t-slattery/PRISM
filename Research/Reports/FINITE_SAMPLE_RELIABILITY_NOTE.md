# FINITE_SAMPLE_RELIABILITY_NOTE

## Policy Status
**Binding for Phase 5 gate enforcement.**
A gate decision is invalid for approval if inferential claims rely on Gaussian-only reasoning in thin-support or extreme-probability cells.

## Why this exists
Phase 4 evidence includes pronounced low-support regions (large LOW_SUPPORT exclusions; many survivors with n<10 and n<20). In such regimes, asymptotic normal approximations can materially misstate uncertainty and induce false approval confidence.

---

## Definitions
- **Thin-support cell:** any analysis cell/stratum with effective sample size <30, or with event count <10 for binary outcomes.
- **Extreme-probability cell:** empirical proportion <0.10 or >0.90, especially with small n.
- **Load-bearing inferential metric:** any metric whose threshold status can alter C2/C3/C4/C6/C7 or final decision.

---

## Required Methods by Context

### 1) Binary/proportion outcomes (coverage, dominance rates, support pass rates)
Use at least one of:
- exact binomial CI/test (Clopper-Pearson or equivalent exact construction),
- Bayesian beta-binomial credible interval,
- bootstrap proportion interval.

**Prohibited as sole method in thin/extreme cells:**
- Wald/normal approximation only.

### 2) Paired metric differences (Brier/log/regret deltas)
Use:
- paired bootstrap CI,
- Wilcoxon signed-rank (recommended primary in non-normal small samples),
- paired t-test only as secondary diagnostic.

Apply multiplicity correction (Holm preferred, Bonferroni acceptable) when multiple hypotheses are tested.

### 3) Tail metrics / quantiles (p10 ROI, downside measures)
Use:
- bootstrap quantile CI or posterior interval methods.

**Prohibited:** Gaussian-only quantile SE approximations in sparse-tail settings.

### 4) Deterministic integrity checks (C1/C5/C8)
No inferential substitution permitted. These are contract checks and must be exact.

---

## Gate Implications (mandatory)

1. **Method noncompliance on load-bearing metric**
   - Criterion status cannot be PASS.
   - If criterion is hard (C1/C5/C8): decision remains `TERMINAL_NO_TRADE` when failed.
   - If criterion is soft: downgrade to FAIL_SOFT.

2. **Interval straddles boundary for load-bearing criterion**
   - Use conservative classification:
     - C2: assign AMBER (or RED if lower bound crosses RED floor).
     - Other soft criteria: FAIL_SOFT.

3. **Gaussian-only evidence in thin/extreme cells**
   - Automatic downgrade of affected criterion to non-pass.
   - `TRADE_PLACEMENT_APPROVED` is disallowed.

4. **Missing inferential artifact for required metric**
   - C8 documentation completeness fails (incomplete evidence fields).

---

## Implementation Notes (for decision packets)
Each inferential field should log:
- method name,
- assumptions,
- interval/test outputs,
- multiplicity correction status,
- sample size / effective sample size.

Recommended JSON snippet:
```json
{
  "metric": "p_n_ge_20",
  "value": 0.66,
  "n": 420,
  "inference": {
    "method": "clopper_pearson",
    "ci": [0.61, 0.70],
    "gaussian_only": false
  },
  "gate_boundary": 0.70,
  "status": "AMBER"
}
```

---

## Alignment Note
`experiments_tierA.md` and `audit_contracts.py` emphasize paired testing, grid requirements, and publication-facing audit discipline; this note extends that discipline into Phase 5 trade gate decisions under finite-sample constraints.
