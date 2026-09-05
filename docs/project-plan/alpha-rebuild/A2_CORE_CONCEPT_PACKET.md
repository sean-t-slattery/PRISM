# A2.0.1 — Core-concept and mathematical-validity packet

**Classification:** pre-A2.0 blocking assessment; **not** an A2 epoch start,
model-tuning artifact, or alpha claim.
**Current decision:** `REVISE / NO MODEL FAMILY APPROVED`.

This packet makes the current PRISM mathematical form falsifiable rather than
assuming it is a source of alpha. Its machine-readable components are:

- [model semantics specification](A2_MODEL_SEMANTICS_SPEC.json)
- [assumption and rejection ledger](A2_ASSUMPTION_AND_REJECTION_LEDGER.json)
- [authoring review](A2_SEMANTIC_REVIEW.json)
- [semantic gate status](A2_SEMANTIC_GATE_STATUS.json)

Reproduce the gate computation without running a model or contacting a venue:

```bash
python3 scripts/alpha_rebuild/validate_a2_semantics.py \
  --out /tmp/a2_semantic_gate_status.json
```

## Result

The packet is syntactically complete, but it must not pass. The review records
`REVISE`, every current material assumption is unresolved, and the authoring
review is explicitly non-independent. The resulting state is
`BLOCKED_NONINDEPENDENT_REVIEW` with **no promotion effect**.

## Core findings

1. The present structural quantity is a deterministic surrogate whose inputs
   are not mapped to observed/estimated Kalshi quantities at decision time.
2. The current ML anchor and pseudo-count strengths are defaults, not values
   reproduced from a frozen outcome-trained model bundle.
3. Treating YES/NO trade size as Binomial evidence for the final outcome has no
   established conditional data-generating justification once executable price
   is known. It may be endogenous flow rather than independent outcome
   evidence.
4. Existing legacy data cannot test the question: it has no arrival-time or
   executable-quote lineage.
5. Conjugate Beta variance is not a trading uncertainty estimate until it is
   tested against outcome calibration and expanded for parameter, dependence,
   selection, quote, and execution uncertainty.

## Required path to a later A2.0 pass

1. Complete A0 and establish an A1-eligible frozen cohort first.
2. Give every latent term and pseudo-count a unit, time-causal data mapping,
   estimator/fixed rationale, and sensitivity range.
3. Pre-register price-conditioned outcome tests against no-trade,
   executable-price-only, and simple outcome-trained baselines.
4. Have an independent reviewer—who did not tune the candidate—record a
   pass/revise/retire decision.
5. If the trade-flow observation model does not show residual outcome
   information beyond executable price, retire it rather than rebranding it.

Publishing a falsification packet early is a truth-repair action. It does not
override the board's sequential A1 → A2 entry condition and does not allow
research-charter, model, replay, or walk-forward work to begin.
