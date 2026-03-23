# PRISM_OVERHAUL_BASELINE_TRUTH_LABEL

Baseline truth before this overhaul pass:
- Current executable trading path is PRISM-adjacent, not genuinely PRISM-driven.
- Candidate discovery and order construction were heuristics-first.
- CAPOPM/PRISM inference components existed in repo but were not mandatory at the candidate-to-order handoff.
- Therefore prior trading outcomes did not validate PRISM as a causal trading model.

Acceptance criteria for this pass:
1. No trade may launch without a PRISM decision artifact.
2. Posterior outputs must control trade/no-trade, side, price cap, and size.
3. Execution harness must remain lifecycle/risk plumbing.
4. Posterior-to-order causality must be auditable.
5. Unit/integration + shadow-mode evidence must pass.
6. Bounded demo validation must run or fail with explicit blocker evidence.
