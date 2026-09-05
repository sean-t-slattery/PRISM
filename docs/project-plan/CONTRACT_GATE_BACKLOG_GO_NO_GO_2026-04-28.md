# Contract-Gate Backlog and Go/No-Go Checkpoint — 2026-04-28

## Status
`B1_B2_B3_B4_B6_B7_B8_DONE / PAPER_MODE_ONLY / NON_AUTHORIZING`

This backlog converts `PAPER_MODE_CONTRACT_IMPLEMENTATION_READINESS_LEDGER_2026-04-28.md` into the next bounded actions that block any broader paper-mode contract implementation.

It is docs/ledger/backlog only. It does **not** add credentials, live reads/writes, execution runners, alternate write paths, or any claim that DOG provides PRISM validation. As of 2026-04-30, PRISM↔DOG collaboration is stood down by `PRISM_DOG_STANDDOWN_NOTE_2026-04-30.md`; DOG-dependent work is not active.

## Go/no-go checkpoint

| Scope | Decision | Reason |
|---|---|---|
| Broader paper-mode contract implementation | **COMPLETE FOR PAPER-MODE CONTROL SCOPE** | B1–B8 are command-backed, including a credential-free bundle artifact. This does not open alpha research epochs, live reads/writes, order placement, or execution authority. |
| PRISM-only contract artifact slices | **GO, bounded** | PRISM may add one missing/exploratory contract artifact plus negative tests at a time, while preserving the current no-live/no-write authority boundary. |
| DOG-dependent implementation work | **DEFERRED / BLOCKED** | PRISM↔DOG collaboration is stood down. Preserved DOG×PRISM result remains `STOP_OR_REFINE`; DOG work requires explicit reauthorization and would still need to beat/materially improve over reciprocal-only without increasing false-pass risk, auditability loss, or lineage ambiguity. |
| External/live/user-authorized expansion | **NO-GO** | No request in this slice grants credentials, live reads/writes, order placement, or production execution authority. |

## DOG checkpoint
DOG×PRISM remains a useful paper stress test, not validation and not live authorization.

Current DOG result: **STOP_OR_REFINE**. Reciprocal-only matched REST on contract classification and false-pass risk while running faster and producing a more stable representation. Therefore every DOG-dependent backlog item below is blocked unless the next DOG evidence package satisfies all of these:
1. beats or materially improves over reciprocal-only on PRISM-relevant contract quality;
2. does not increase false-pass risk;
3. does not increase auditability reconstruction loss or lineage ambiguity;
4. remains paper/mock-only unless a separate explicit authority decision exists.

## Backlog

| ID | Blocking obligation | Gate class(es) | Owner lane | Current state | Verification requirement | Entry / unblock condition |
|---|---|---|---|---|---|---|
| B1 | Define `signal_eligibility_contract.json` or equivalent table-backed artifact with posterior schema, provenance, freshness/calibration, abstention, and theorem-assumption pass/fail fields. | Signal eligibility | PRISM-only | satisfied | `python3 -m unittest -q tests.test_signal_eligibility_contract` passes against `docs/project-plan/contracts/signal_eligibility_contract.json`; negative cases cover stale posterior, missing provenance, low confidence, contradictory evidence, and invalid theorem assumptions. | Keep green while future paper-mode signal claims route through the evaluator; no live/write authority follows. |
| B2 | Map theorem assumptions into explicit signal eligibility checks rather than prose-only claims. | Signal eligibility, artifact requirements | PRISM-only | satisfied | `python3 -m unittest -q tests.test_theorem_assumption_mapping` passes against `docs/project-plan/contracts/theorem_assumption_signal_mapping.json`; every promoted theorem assumption has a named field, required pass value, fail-closed reason, and artifact location. | Keep green; no promoted theorem claim may enter signal eligibility without the mapping check. |
| B3 | Define paper-mode execution-gating contract for sanctioned path, `decision_artifact_id`, approval/default-off semantics, and negative cases. | Execution gating | PRISM-only | satisfied | `python3 -m unittest -q tests.test_execution_gating_contract` passes against `docs/project-plan/contracts/execution_gating_contract.json`; negative cases cover missing artifact id, missing paper approval, default-off mode, no-trade skip, live-write request rejection, order-placement request rejection, and expired paper approval. Existing write-path audit and `create_order` grep remain unchanged. | Keep green; no paper execution candidate may advance without artifact linkage, explicit paper-only approval, default-off semantics preserved, and no live/write request. |
| B4 | Define paper-mode risk throttle contract and machine-readable throttle config. | Risk throttles | PRISM-only | satisfied | `python3 -m unittest -q tests.test_risk_throttle_contract` passes against `docs/project-plan/contracts/risk_throttle_contract.json`; negative cases cover max notional, size, market-count, concentration, drawdown, stale-data safe stop, confidence-to-position limits, error-rate, and manual reset. | Keep green; failures remain artifact-backed, paper-mode-only, and non-live. |
| B5 | Choose paper-mode risk-throttle numeric defaults where repo policy cannot infer safe values. | Risk throttles | chairman/user decision | satisfied for paper fixtures | `risk_throttle_contract.json` records `numeric_default_policy: conservative_fixture_only_placeholders_not_live_sizing`; values are not live sizing policy. | Any move from fixture placeholders to production/live sizing still requires explicit future authorization. |
| B6 | Define monitoring invariant contract for heartbeat/freshness, reconciliation, feed contradiction, alert thresholds, safe-stop transitions, and degraded/blocked/unauthorized labels. | Monitoring invariants | PRISM-only | satisfied | `python3 -m unittest -q tests.test_monitoring_invariant_contract` passes against `docs/project-plan/contracts/monitoring_invariant_contract.json`; negative cases cover stale heartbeat, reconciliation mismatch, feed contradiction alert, degraded runtime, blocked runtime, unauthorized runtime, alert threshold, and safe-stop/manual-reset disposition. | Keep green; monitoring labels remain paper-mode-only and non-authorizing. |
| B7 | Define implementation-facing artifact manifest schema tying posterior, decision, paper execution, hashes, retention, current-truth updates, and stale-claim demotion. | Artifact requirements | PRISM-only | satisfied | `python3 -m unittest -q tests.test_artifact_requirement_contract` passes against `docs/project-plan/contracts/artifact_requirement_contract.json`; a valid fixture proves deterministic IDs, hash integrity, posterior → decision → paper-execution linkage, immutable retention, and truth/demotion metadata. | Keep green; every paper-mode bundle must preserve append-only lineage and non-authorizing semantics. |
| B8 | Create a full paper-mode contract bundle runner/check that evaluates the five gate classes together without credentials or live writes. | All five | PRISM-only | satisfied | `env -u KALSHI_PRIVATE_KEY_PATH -u KALSHI_KEY_ID -u KALSHI_KEY_SECRET -u KALSHI_BEARER_TOKEN python3 scripts/run_paper_mode_contract_bundle.py --out <artifact.json>` writes a PASS artifact for the six required checks and exits nonzero if a credential variable is present. The write audit and `create_order` grep remain unchanged. | Keep green; the bundle remains fixture-only, credential-free, non-executing, and non-authorizing. |
| B9 | Provide any DOG-side replacement/improvement evidence for PRISM-facing contract quality. | Signal eligibility, monitoring invariants, artifact requirements | defer | deferred / blocked | No active verification while PRISM↔DOG is stood down. If explicitly reauthorized, DOG evidence must compare against reciprocal-only and show better or materially improved contract quality without higher false-pass risk, auditability loss, or lineage ambiguity. | Requires explicit reauthorization; otherwise defer. |
| B10 | Decide whether DOG×PRISM should continue after STOP_OR_REFINE or be deferred while PRISM-only contract artifacts are built. | Cross-collaboration planning | external/user decision | satisfied: deferred | Chairman directive on 2026-04-30 stands down PRISM↔DOG collaboration; see `PRISM_DOG_STANDDOWN_NOTE_2026-04-30.md`. | Only a future explicit reauthorization can reopen this lane. |
| B11 | Defer any live/write, credentialed, or production execution expansion. | Execution gating, authorization boundary | defer | deferred | No verification beyond preserving absence of new live/write paths in this slice. | Only an explicit future authorization can move this out of defer; this backlog cannot. |

## Recommended next bounded slice
No further PRISM-only theorem-to-contract slice remains. Preserve B1–B8 regression coverage and follow the alpha-rebuild board's ordered A1 settlement path.

Reason: B1–B8 are now satisfied in paper mode. The contract-gate backlog is supporting control evidence only; it cannot substitute for labelled A1 data or permit out-of-order alpha/model work.

Minimum verification for the next slice remains:
```bash
env -u KALSHI_PRIVATE_KEY_PATH \
    -u KALSHI_KEY_ID \
    -u KALSHI_KEY_SECRET \
    -u KALSHI_BEARER_TOKEN \
    python3 -m unittest -q tests.test_prism_execution_bypass_audit

grep -RIn "create_order(" scripts src tests --include='*.py' | grep -v archive

git diff --check
```

## Current conclusion
The PRISM-only theorem-to-contract path is complete with B1–B8 satisfied. It remains paper-mode-only and non-authorizing. DOG-dependent work is deferred/blocked by the 2026-04-30 stand-down directive, while the alpha-rebuild path remains gated by A1 settlement evidence.
