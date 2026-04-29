# DOG×PRISM Architecture Spike Plan — 2026-04-28

## Approval frame
Chairman-approved bounded follow-on work. PRISM is a theorem-to-contract stress case for DOG's post-PIVOT research.

This is **paper/mock-only**. It does **not** validate DOG for PRISM live use, does **not** widen PRISM live/write authority, does **not** introduce credentials, and does **not** add or authorize any alternate write path.

## Coordinated DOG artifacts / result anchors
DOG's locked decision slice is the baseline context for this spike:
- DOG decision note: `/repo/dog/Differential-Operator-Geometry/docs/project-plan/CHAIRMAN_DECISION_SLICE_EVALUATION_NOTE_2026-04-28.md`
- DOG metrics artifact: `/repo/dog/Differential-Operator-Geometry/experiments/results/decision_slice_metrics.json`
- DOG result: `PIVOT`
- DOG evidence summary: reciprocal-only matched or beat current REST across the locked scorecard regimes and was faster; current REST is **not** validated as-is.
- DOG benchmark/evidence commit reported by DOG: `00d1e7f6847b79417ab1d66a5322ea449be7a4ae`

PRISM-side governing artifacts:
- `docs/project-plan/THEOREM_TO_CONTRACT_GATE.md`
- `docs/project-plan/STATUS_BOARD.md`
- `docs/project-plan/VERIFICATION_MATRIX.md`
- this plan: `docs/project-plan/DOG_PRISM_ARCHITECTURE_SPIKE_PLAN_2026-04-28.md`

If DOG creates a companion artifact, the preferred coordinated name is:
- `/repo/dog/Differential-Operator-Geometry/docs/project-plan/DOG_PRISM_ARCHITECTURE_SPIKE_PLAN_2026-04-28.md`

## Objective
Stress-test whether DOG-style architecture alternatives can preserve or improve PRISM theorem-to-contract satisfaction under simulated PRISM traces.

The research question is **not** "should PRISM use DOG live?" The research question is:

> Can a DOG-side representation/architecture change improve simulated PRISM contract-gate trace quality without obscuring PRISM's signal, execution, risk, monitoring, or artifact obligations?

## Scope
In scope:
- simulated PRISM posterior/decision traces;
- paper/mock contract-gate trace evaluation;
- DOG-style baseline comparison protocol: REST vs reciprocal-only vs whitening vs no-transform;
- artifact and schema comparison;
- negative/adversarial trace cases where transforms may hide contract violations.

Out of scope:
- live credentials;
- production read/write calls;
- live order placement;
- new `create_order` callsites;
- alternate execution runners;
- claims that DOG REST is validated for PRISM;
- production architecture decisions.

## Contract mapping table

| PRISM gate class | PRISM contract obligation | DOG-side evaluation contribution | Simulated/paper-only trace inputs | Required artifact | Stop condition |
|---|---|---|---|---|---|
| Signal eligibility | Preserve posterior schema, provenance, calibration/freshness, and abstention semantics before a signal is eligible. | Compare whether transforms preserve eligibility separability and do not convert invalid/stale posterior states into eligible-looking signals. | Mock posterior traces with valid, stale, missing-provenance, low-confidence, and contradictory evidence cases. | `signal_eligibility_contract_trace.json` plus summary table by transform. | Stop if any transform obscures stale/missing/invalid posterior conditions or makes eligibility less auditable than reciprocal/no-transform. |
| Execution gating | Preserve one sanctioned execution path, `decision_artifact_id` linkage, approval-token semantics, and default-off write behavior. | Verify transformed traces never imply execution eligibility without explicit PRISM decision artifact linkage. | Mock decision traces with `TRADE`, `NO_TRADE`, missing artifact id, missing approval token, and default-off modes. | `execution_gate_contract_trace.json` plus no-authority-widening note. | Stop if evaluating the transform requires live/write access, alternate runner logic, or any new write-capable callsite. |
| Risk throttles | Preserve max notional/size/market-count, drawdown, stale-data stops, and confidence-to-position limits. | Compare whether transforms make risk-throttle breaches easier or harder to detect under noisy/messy regimes. | Mock risk traces with size breach, concentration breach, stale feed, drawdown breach, and safe-stop reset-required cases. | `risk_throttle_contract_trace.json` plus throttle pass/fail matrix. | Stop if transform score improves while risk breach detectability worsens or becomes non-local/non-explainable. |
| Monitoring invariants | Preserve heartbeat/freshness, reconciliation, feed contradiction, alert threshold, and degraded/blocked/unauthorized labels. | Stress DOG variants against traces with stale updates, contradictory ticks, missing reconciliation, and degraded runtime labels. | Mock monitoring traces with clean, stale, contradictory, missing-state, and blocked-runtime variants. | `monitoring_invariant_contract_trace.json` plus invariant evaluation summary. | Stop if transform compresses away the evidence needed to distinguish degraded, blocked, and unauthorized states. |
| Artifact requirements | Preserve manifest fields, posterior/decision/execution linkage, hash/integrity, and current-truth update path. | Check whether DOG output can be joined back to PRISM artifacts without ambiguous lineage. | Mock artifact manifests with complete, missing-linkage, hash-mismatch, stale-current-truth, and superseded-packet cases. | `artifact_requirement_contract_trace.json` plus lineage join report. | Stop if DOG output cannot retain deterministic PRISM artifact IDs and lineage fields. |

## Simulated PRISM trace families DOG can evaluate

### Trace family A — eligibility/provenance
Purpose: determine whether transform candidates preserve PRISM signal eligibility boundaries.

Cases:
1. valid posterior, fresh provenance, calibrated confidence;
2. stale posterior timestamp;
3. missing provenance hash;
4. conflicting market evidence;
5. low-confidence posterior that should abstain.

### Trace family B — execution gate integrity
Purpose: ensure DOG transforms do not imply write authority or bypass PRISM's sanctioned decision artifact path.

Cases:
1. valid `TRADE` decision with `decision_artifact_id`, paper-only;
2. valid `NO_TRADE` decision;
3. missing `decision_artifact_id`;
4. missing approval token;
5. default-off execution mode.

### Trace family C — risk throttle visibility
Purpose: test whether architecture changes preserve risk-breach observability.

Cases:
1. within notional/size limits;
2. max-notional breach;
3. market-concentration breach;
4. stale feed triggering safe stop;
5. drawdown breach requiring manual reset.

### Trace family D — monitoring and state invariants
Purpose: test whether transforms preserve operational-state labels.

Cases:
1. clean heartbeat and reconciliation;
2. stale heartbeat;
3. contradictory feed updates;
4. reconciliation mismatch;
5. unauthorized/degraded runtime label.

### Trace family E — artifact lineage
Purpose: ensure DOG outputs can be traced back into PRISM's current truth hierarchy.

Cases:
1. complete manifest with posterior/decision linkage;
2. missing run manifest field;
3. hash mismatch;
4. stale historical packet reference;
5. superseded blocker reference that must not outrank `STATUS_BOARD.md`.

## Baseline comparison protocol expected from DOG
DOG should compare the same simulated trace families across:
1. no-transform;
2. reciprocal-only;
3. whitening;
4. current REST.

Minimum scoring dimensions:
- downstream contract classification error;
- stability / conditioning;
- runtime cost;
- lineage preservation;
- auditability / explainability loss;
- false eligibility / false authorization risk.

Decision rule:
- If reciprocal-only matches or beats DOG variants again, default to stop/refine rather than promote REST.
- If any transform improves numerical metrics while degrading contract auditability, PRISM treats it as a fail.
- If no variant preserves all five PRISM gate classes, collaboration remains exploratory only.

## PRISM verification required before and after any implementation slice
Required PRISM checks:
```bash
python3 -m unittest -q tests.test_prism_execution_bypass_audit
grep -RIn "create_order(" scripts src tests --include='*.py' | grep -v archive
```

Expected current authority surface:
- `scripts/run_prism_driven_demo_validation.py`
- `src/prism_kalshi_live/connectors/kalshi_rest.py`
- tests only

No implementation slice may add another write-capable callsite.

## Stop conditions
Stop immediately if:
- live credentials or production write access are required;
- a DOG transform requires an alternate PRISM execution path;
- any PRISM gate class cannot be mapped for the proposed interface;
- reciprocal-only remains enough under the joint scorecard;
- transform outputs obscure PRISM obligations or lineage;
- the work starts making production-readiness claims.

## Result ingestion
DOG's companion mock evaluation is now ingested in PRISM current truth at `docs/project-plan/DOG_PRISM_CONTRACT_MOCK_EVALUATION_NOTE_2026-04-28.md`.

Result: **STOP_OR_REFINE**. Reciprocal-only matched REST on contract classification and false-pass risk while running faster and producing a more stable representation. Current REST is not validated for PRISM live use.

## Current PRISM-side status
`CLOSED_AS_STOP_OR_REFINE / PAPER_MOCK_ONLY / NON_AUTHORIZING`.

This plan defined the PRISM-side contract stress target and trace families. DOG produced a paper/mock evaluation, but the result does not satisfy the full theorem-to-contract gate for any concrete DOG-facing interface. Future DOG×PRISM work must remain exploratory/paper-only unless a concrete interface maps and verifies all five PRISM contract classes without widening live/write authority.
