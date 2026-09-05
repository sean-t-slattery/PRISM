# PRISM / PRISM-KALSHI Alpha Rebuild Status Board

_Last updated: 2026-09-05_
_Authority: this file is the current operating truth for the alpha rebuild. It supersedes the prior readiness-oriented status-board objective, while preserving its paper-only and explicit-approval boundary._
_2026-09-05 revision record: repository baseline `fe6a6b52657772f89fdb4e3add5c55b460ded21d`; no model, dataset, or evaluation artifact and no cohort were changed. A2.0/AR-010 were added to make core-concept validity a blocking gate; no alpha or readiness state was promoted._
_2026-09-05 implementation update: working tree based on `fe6a6b52657772f89fdb4e3add5c55b460ded21d`. A0.1 containment is complete and command-backed. A0.2's offline V2 fixture suite passes; authenticated demo REST, lifecycle reconciliation, dedicated-host parity, a public orderbook WebSocket subscription, one bounded public 404 case, and an eight-scenario fail-closed retry/idempotency contract now pass. A0.2 nevertheless remains a **NO-GO** because the installed key is read+write rather than read-only scoped, production authenticated lifecycle parity is untested, broader authenticated/throttling error coverage is incomplete, and the idempotency contract lacks independent and later authorized venue validation. The A1 legacy-candidate audit and pre-A2 semantic packet are blocking evidence only; no model, eligible dataset, evaluation artifact, cohort, alpha, or readiness state was promoted._
_2026-09-05 authority and A1 start update: the user explicitly accepted the installed read/write credential for application-enforced read-only research. The venue least-privilege test remains **WAIVED, NOT PASSED**. Commit `14246344eafd34ae4456f42d4061329fbb3ed4d1` freezes the exception and production probe; an independent reviewer returned `PASS_WITH_EXCEPTION_FOR_A1_PUBLIC_READ_ONLY_DATA_FOUNDATION_ONLY`. A1 then captured a pre-registered, unauthenticated production REST seed partition. Its seed-quality gate passes, but A1 exit remains **NO-GO** pending the registered observation duration, complete resolution linkage, and independent review. No strategy, alpha, shadow, write, capital, or pilot state was promoted._
_2026-09-05 economic-viability update: a dedicated Economic Viability Mastery Track has been added below. It treats prediction-market frictions as testable opportunities rather than as assumed alpha. The immediate A1 path is now concrete: the clean-tree, code-hashed candidate spec requires 181 five-second snapshots (at least 900 seconds), not the seed's five snapshots. This strengthens the data foundation only; no economic, model, readiness, or trading claim was promoted._
_2026-09-05 A1 retry update: V2's public discovery request succeeded but produced no event within its pre-registered four-hour horizon; its raw payload and `SELECTION_RULE_NO_MATCH` failure are retained. V3 is a new, explicitly superseding non-price selection rule with a 12-hour maximum horizon and the same 900-second, clean-tree capture contract. This is a capture-spec revision only; it neither repairs nor discards V2 and does not promote a cohort, alpha, readiness, or trading state._
_2026-09-05 A1 candidate-capture update: V3 captured `KXHIGHNY-26SEP05` over 1204.820488 seconds: 181 snapshots, six contracts, 2,354 successful unauthenticated GETs, 3,245 canonical records, 1,086 executable quotes, and zero request/hash/contract/duplicate/crossed-quote failures. The independent offline validator recomputed all 2,358 artifacts with the same `PASS` capture-quality result. A1 exit remains **NO-GO** solely because all six resolution labels are unavailable; no model, economic, readiness, or trading state was promoted._
_2026-09-05 authorization and venue-evidence update: the user authorized settlement-data acquisition, an independent A1 evaluator, fresh venue evidence, and pilot progression. A fresh strict GET/subscribe-only demo conformance run again passes lifecycle reconciliation and WebSocket subscription, but confirms the active key remains read+write and that no production credential is configured; A0 operational exit remains **NO-GO**. The new A7 authorization record deliberately records this authority without inventing a capital/loss limit, permitted markets, write boundary, credential environment, or emergency-stop authority. No order or write call was authorized or made._
_2026-09-05 settlement and independent-review update: an independent evaluator rehashed all 2,358 candidate artifacts and verified code lineage, returning **PASS** for capture quality and **REVISE / A1 EXIT NO-GO** overall. A fresh six-contract public `GET /markets/{ticker}` settlement append then passed transport and retained six still-active, unlabelled responses with zero credentials or mutations. A1 remains label-pending; no model, economic, readiness, or pilot state was promoted._
_2026-09-05 B7 paper-contract update: the PRISM-only artifact-requirement contract now deterministically links posterior, decision, and paper-execution payloads through checked hashes and append-only retention; it also requires current-truth and stale-claim-demotion metadata. Its static negative tests pass. This is supporting paper-mode governance only: no A1/A2/alpha/readiness/pilot state changed, and B8 remains the final paper-contract backlog item._
_2026-09-05 B8 paper-contract update: a credential-free runner now validates every B1–B7 contract against one deterministic paper fixture and writes a single PASS/FAIL artifact; any configured Kalshi credential variable fails closed. This completes the theorem-to-contract supporting-control backlog only. It does not start A2, alter the A1 label dependency, authorize a venue call, create a model/execution claim, or change pilot readiness._
_2026-09-05 compatibility-maintenance update: the flat-prior test surface now uses the NumPy 2-compatible trapezoid integration API (with backward compatibility), and synthetic-run manifests retain their source synthetic configuration. The isolated dependency-backed flat-prior suite passes. This corrects test/runtime compatibility only; no dataset, model, alpha, readiness, or pilot state changed._

## 1. Executive state

### Program decision

`ALPHA_REBUILD / RESEARCH_AND_READ_ONLY_ONLY / NO_STRATEGY_PROMOTED / NO_LIVE_OR_DEMO_WRITE_EXPANSION`

PRISM is **not currently a viable trading system or a validated source of alpha**. It is a repository with useful Bayesian research components, partial exchange connectivity, a bounded order-control path, and paper-mode governance contracts. Those pieces do not yet form a time-causal, cost-aware, statistically supported trading process.

The program is therefore being reset around one falsifiable question:

> Does a pre-specified PRISM-derived forecast contain calibrated information beyond the contemporaneously executable Kalshi price, sufficient to overcome all trading costs and implementation shortfall on unseen data?

Until that question is answered affirmatively under the gates in this board, every model is research-only. A completed fill, a passing control test, a simulator PnL result, a dashboard, or a posterior artifact is **not** an alpha claim and is **not** permission to trade.

The current mathematical form is a research hypothesis, not a program premise. Before the program develops or tunes any PRISM model, it must establish what each quantity means, how it is observed or estimated at decision time, why its likelihood is appropriate for market data, and what result would reject it. A mathematically valid update under the wrong observation model is not valid trading evidence.

### What the rebuild is—and is not

| This rebuild is | This rebuild is not |
|---|---|
| An evidence program to discover, quantify, and either validate or reject a narrowly defined information advantage | A project to make old backtests look live-ready |
| A time-causal research and simulation system with an auditable research-to-execution lineage | A demo-order, fill-and-flatten, or API-readiness campaign |
| A staged path that can terminate a failed model family honestly | A commitment to preserve PRISM’s present mathematical form regardless of results |
| A controlled route to an explicitly authorized pilot only after independent evidence exists | An authorization packet, capital allocation, or instruction to send orders |

## 2. Current factual assessment

### Current capability map

| Capability | Current state | Why that state is assigned | Promotion consequence |
|---|---|---|---|
| Independent predictive alpha | **UNPROVEN** | No result demonstrates incremental, out-of-sample predictive information beyond executable market price | Cannot trade on a model claim |
| Historical backtest validity | **INSUFFICIENT FOR PROMOTION** | Stage 7 selects from final posterior values, can substitute model probability for entry price, and explicitly lacks time-of-decision, spread, slippage, latency, and fill realism | Historical PnL is hypothesis-generation only |
| Market and outcome dataset | **A1 IN PROGRESS / CAPTURE-QUALITY INDEPENDENTLY PASSED / EXIT NO-GO** | A six-contract public-production candidate has immutable raw payloads, event/quote ledgers, arrival times, hashes, and an as-of manifest over 1204.820488 seconds. The independent review rehashed all 2,358 artifacts; a fresh append found all six markets still active and unlabelled | May append provenance-backed post-settlement labels, freeze a combined manifest, and obtain a new independent review only; no modelling, replay, or holdout claim |
| PRISM live decision | **NOT RESEARCH-LINKED** | The current demo runner can construct a decision artifact, but the audited real demo used zero tape observations, default prior settings, and disabled corrections | Artifact-linked order routing is not model validation |
| Candidate selection | **HEURISTIC-TAINTED / RETIRED** | Historical legacy runners selected from spread/depth and constructed order side/price/size heuristically; their launchers are now retired and remain separate from alpha evidence | Legacy outcomes cannot validate PRISM |
| Execution interface | **READ-ONLY / A0.2 EXITED FOR A1 UNDER EXCEPTION / OPERATIONAL NO-GO** | Mutation names are fail-closed stubs; fresh demo lifecycle/WebSocket evidence passes, while the active key remains read+write and no production credential establishes account/WebSocket parity | Supports A1 public data collection only; A6-A8, account compatibility, mutation, and pilot claims remain blocked |
| State, reconciliation, and fail-closed controls | **PARTIAL / PAPER-MODE PROVEN** | Phase 19 and negative-path controls have meaningful verification evidence; current risk/execution contracts explicitly remain paper-only and non-authorizing | Necessary engineering foundation, not a trading green light |
| Legacy write-surface containment | **CONTAINED / MUTATIONS RETIRED** | Legacy launchers now exit before setup, connector mutation names are fail-closed stubs, and an AST/call-graph audit replaces the regex-only check | Does not establish current API compatibility, an execution path, or authority to trade |
| Live or demo trading authorization | **NOT APPROVED** | The alpha proof chain, current API compatibility proof, and an explicit external risk decision are absent | All agents remain read-only/offline unless explicitly reauthorized |

### Evidence supporting the reset

- `Phase 4/PHASE4_TRADE_PLACEMENT_POSTMORTEM.md` documents low support, regime concentration, incomplete candidate continuity, and shallow deployment-transfer evidence despite strong-looking simulation outputs.
- `src/prism_director/stage7/backtest.py` uses `p_final` to decide and allows model-probability-derived entry fallback. Its own generated limitations state that time-indexed signals and realistic execution modelling are absent.
- `src/prism_director/trading/prism_decision.py` is a genuine decision-artifact seam, but its defaults are not a frozen research model. `scripts/run_prism_driven_demo_validation.py` currently passes only a notional cap into that decision builder.
- `scripts/kalshi/run_demo_websocket_fill_cycle.py`, `scripts/kalshi/run_unrestricted_demo_ladder.py`, and `scripts/kalshi/run_restricted_demo_campaign.py` were tracked legacy heuristic execution paths despite historical closeout language that called them absent from the active surface; they are now retained only as guarded retired entrypoints.
- `src/prism_director/trading/execution_gating.py` and `src/prism_director/trading/risk_throttles.py` describe their own contracts as paper-only and non-authorizing.
- `src/prism_kalshi_live/connectors/kalshi_rest.py` requires a current API compatibility review and V2 migration test against the official Kalshi interface before it can support any future pilot. The official documentation, not an old repository response, is authoritative for the current API contract.

## 3. Non-negotiable proof chain

No result may skip a link in this chain. A later green link cannot repair an earlier missing or red link.

```text
economic hypothesis
    -> point-in-time data and labels
    -> model semantics, identifiability, and falsification plan
    -> leakage-safe feature construction
    -> market-price baseline comparison
    -> calibrated forecast / uncertainty estimate
    -> executable-price, fee, and fill simulation
    -> independent walk-forward evaluation
    -> shadow decision logging and reconciliation
    -> explicitly authorized, bounded pilot
```

### The economic decision rule

For each decision time `t`, the system must estimate a probability `q_t` using only data available at or before `t` and make no trade unless a conservative lower bound on net edge is positive:

```text
YES: lower_confidence_bound(q_t - executable_yes_ask_t - all_costs_t) > 0
 NO: lower_confidence_bound((1 - q_t) - executable_no_ask_t - all_costs_t) > 0
```

`all_costs_t` includes venue fees, bid/ask spread, expected slippage, partial-fill/cancel effects, latency, adverse-selection allowance, and any strategy-specific carrying or settlement cost. The exact uncertainty method, costs, and thresholds must be pre-registered before each held-out evaluation. They must not be selected after seeing PnL.

A posterior mean alone is insufficient. It must be calibrated, incremental to the market baseline, stable under perturbation, and linked to an executable quote and a frozen model/data artifact.

## 4. Program boundaries and authority

### Permitted now

- Read-only market-data collection with approved credentials and explicit data lineage.
- Historical-data ingestion, normalization, replay, simulation, model research, calibration, and independent audit.
- Read-only API migration checks, mock tests, state/reconciliation work, documentation, and safety hardening.
- Retiring or disabling legacy write surfaces and making existing controls stricter.

### Not permitted now

- New demo or production order placement in the name of alpha validation.
- Capital allocation, autonomous strategy promotion, broad market scanning for execution, or expansion of write-capable scripts.
- Treating fixture thresholds, demo fills, synthetic performance, or paper-mode contract checks as evidence that a strategy should trade.
- DOG integration, cross-domain expansion, or new model families that bypass the alpha proof chain.

### Human authority required before any later pilot

Only the user may authorize all of the following together: a capital/risk envelope, permitted markets, credential scope, a production or demo write boundary, emergency-stop authority, and the gate-specific evidence review. No agent, test, status label, or model artifact can supply that authorization.

## 5. Alpha-rebuild release epochs

The epochs are sequential. Work may proceed within an epoch in parallel only when it cannot alter another lane’s raw data, frozen evaluation set, or acceptance decision.

| Epoch | Objective | Current state | Entry condition | Exit evidence | Hard stop / demotion condition |
|---|---|---|---|---|---|
| A0 — Containment and truth repair | Eliminate ambiguity about what can write, what historical results mean, and what evidence is current | **COMPLETE FOR A1 PUBLIC READ-ONLY ENTRY UNDER REVIEWED EXCEPTION** | This board accepted as current truth | Legacy launcher disposition, write-call graph, connector compatibility report, scope exception, independent adjudication | Any undocumented write path, mutable evidence, credential use outside the exception, or treating failed production account/WebSocket parity as proven |
| A1 — Point-in-time data foundation | Build a canonical event, book, trade, resolution, and external-signal store | **IN PROGRESS — CAPTURE QUALITY INDEPENDENTLY PASSES; EXIT NO-GO** | A0 research-path containment complete under the reviewed exception | Immutable partitions, schema registry, source timestamps, arrival timestamps, checksums, coverage/freshness/completeness reports | Missing as-of timestamps, untraceable revisions, unresolved clock/source ambiguity, or no resolution linkage |
| A2.0 — Core concept and mathematical validity | Establish PRISM as an empirically identifiable model candidate rather than an assumed source of truth | **NOT STARTED** | A1 data-quality gate passes for a frozen cohort | Model-semantics specification, assumption/rejection ledger, information-mechanism map, outcome-based benchmark design, and independent semantic review | A latent quantity has no observable/estimable meaning; the likelihood treats endogenous flow as independent outcome evidence without support; parameters cannot be identified as-of; or the claimed mechanism has no plausible testable route beyond price |
| A2 — Research specification and market baseline | Define the exact forecast question and prove a fair market-price benchmark | **NOT STARTED** | A2.0 passed for the proposed model family | Strategy charter, market taxonomy, no-trade baseline, executable-price baseline, pre-registered splits, power plan | A strategy lacks an information source beyond price or cannot state its counterfactual baseline |
| A3 — Model and calibration research | Establish whether a PRISM-derived model adds calibrated information beyond baseline | **NOT STARTED** | A2 charter frozen | Versioned model bundle, feature/parameter registry, calibration report, ablations, stability and sensitivity reports | No incremental forecast value, poor calibration, feature leakage, or dependence on one narrow regime |
| A4 — Execution-faithful replay | Estimate net economics using event-time market mechanics rather than terminal-price proxies | **NOT STARTED** | A3 has at least one frozen candidate | Deterministic replay engine, order/queue assumptions, fees, latency, cancel/partial-fill logic, reconciled simulated ledger | Any result depends on model-priced fills, future quotes, ignored fees, or unvalidated fill assumptions |
| A5 — Independent walk-forward adjudication | Test frozen candidates on untouched chronological data | **NOT STARTED** | A4 simulator audited | Holdout manifest, per-decision log, baseline comparison, calibrated forecast metrics, net-PnL uncertainty, regime and cost sensitivity | Net result is not robustly positive after costs and uncertainty, or advantage does not exceed baseline |
| A6 — Shadow operations | Observe decisions and simulated fills from the frozen live-equivalent pipeline without orders | **NOT STARTED** | A5 passes independent review | Read-only feed health, decision/fill shadow log, replay parity, reconciliation, stale-data and fail-closed drills | Feed/replay divergence, missing lineage, API incompatibility, or control-plane failure |
| A7 — Controlled pilot proposal | Assemble a reviewable request for a narrowly bounded, explicitly authorized pilot | **USER AUTHORITY RECORDED / ACTIVATION LOCKED** | A0–A6 green plus concrete risk parameters | Pilot packet, capital/loss limit, permitted markets, write boundary, emergency-stop authority, current API conformance, runbook, independent signoff | Any missing parameter, stale evidence, or non-green prior gate returns program to A6/A0 as appropriate |
| A8 — Pilot learning loop | Measure real implementation shortfall and decide retain, revise, or retire | **LOCKED** | A7 explicitly authorized | Venue-reconciled ledger, realized cost and fill analysis, model-vs-market attribution, post-pilot independent review | Any risk breach, unreconciled state, execution shortfall that eliminates edge, or statistical failure |

## 6. Required research artifacts

Every artifact below must be immutable once an evaluation window is frozen. Revisions create a new artifact id; they never overwrite or silently relabel an old result.

### A. Data and lineage artifacts

- `DATASET_MANIFEST`: source, entitlement, instrument universe, retrieval time, source event time, arrival time, schema version, hash, revision policy, and resolution source.
- `MARKET_EVENT_LEDGER`: append-only trades, L1/L2 quote changes, auctions/halts, order lifecycle events, and explicit gaps.
- `RESOLUTION_LINKAGE`: market-to-outcome mapping, resolution timestamp, source, ambiguity/exclusion reason, and label freeze time.
- `DATA_QUALITY_REPORT`: duplicate rate, missingness, crossed/stale quote rate, clock skew, endpoint errors, coverage by market and regime, and reconciliation with raw source counts.
- `AS_OF_VIEW_MANIFEST`: exact data cutoff and query lineage used by every feature/decision run.

### B. Model and strategy artifacts

- `MODEL_SEMANTICS_SPEC`: defines the resolved outcome `Y_m`, decision-time information set `I_t`, forecast target `q_t = P(Y_m = 1 | I_t)`, every latent quantity, its units, source/arrival-time availability, estimation procedure, likelihood, parameter-identification argument, and uncertainty treatment. It must state why any quote, book, or trade-flow term supplies information after conditioning on the executable market price.
- `ASSUMPTION_AND_REJECTION_LEDGER`: for each prior, pseudo-count, correction, independence/dependence claim, structural mapping, and execution assumption: its rationale, observable implication, pre-specified test, owner, result, and revise/retire action if it fails.
- `RESEARCH_CHARTER`: the hypothesis, eligible market class, decision horizon, entry/exit rules, feature set, target definition, baseline, cost model, primary metric, stopping rule, and split plan.
- `MODEL_BUNDLE`: immutable code revision, parameters, priors, calibration map, correction settings, feature definitions, training data manifest, and model hash.
- `DECISION_RECORD`: market, decision timestamp, full as-of data pointer, executable bid/ask/depth, `q_t`, uncertainty, baseline forecast, net-edge calculation, no-trade reason or order intent, and model bundle id.
- `CALIBRATION_AND_ABLATION_REPORT`: Brier/log-loss, calibration curve, interval coverage, conditional calibration by market/regime, and incremental result versus price-only and simpler baselines.
- `ROBUSTNESS_REPORT`: sensitivity to data gaps, latency, fee schedule, spread, fill assumptions, feature removal, parameter perturbation, market exclusions, and regime changes.

### C. Execution and evaluation artifacts

- `REPLAY_SPEC` and `REPLAY_RESULT`: deterministic event ordering, order priority/queue model, latency profile, fill/cancel rules, fee schedule version, and full simulated ledger.
- `WALK_FORWARD_MANIFEST`: pre-registered train/tune/holdout windows, embargo/purge rules, frozen candidate list, and power calculation.
- `ADJUDICATION_REPORT`: primary and secondary results, uncertainty intervals, multiplicity treatment, baseline comparison, economic attribution, and a single promote/revise/retire conclusion.
- `SHADOW_PARITY_REPORT`: live read-only decisions compared to the same frozen replay implementation, including data lateness, missing events, and calculation mismatches.
- `VENUE_RECONCILIATION_REPORT` for any authorized pilot: source-of-truth orders, fills, positions, fees, cash, exposures, and incident resolution.

## 7. Research integrity rules

### Time causality and leakage

1. A feature is usable only if its source event time **and** arrival time precede the decision timestamp.
2. Training, tuning, and test windows are chronological. Related contracts, events, and resolution clusters require embargo/purge rules to prevent information bleed.
3. Resolution labels are unavailable to the decision process and may enter only after the label-freeze rule defined in the charter.
4. Final posterior values, terminal prices, post-decision quote snapshots, and future revisions may not determine an earlier decision or its assumed entry.
5. A missing quote, missing tape, stale event, unknown fee, or unlinked resolution is a failed/abstained observation—not a value to fill with a model estimate.

### Core-concept and mathematical validity

1. A posterior is an outcome forecast only when its prior, likelihood, and conditioning information correspond to a documented data-generating claim. Correct Beta–Binomial arithmetic does not establish that market-side trade volume is independent evidence about the eventual outcome.
2. The executable market price is the mandatory reference point. A PRISM term may claim alpha only by demonstrating predictive residual information after conditioning on that price at the same decision time; it may not count the market's own information twice as an independent signal.
3. Every prior strength, pseudo-count, correction, structural parameter, and regime weight must have a unit, a time-causal input mapping, an estimator or declared fixed rationale, and a registered sensitivity range. Untestable defaults are not permitted in an alpha candidate.
4. The model family must begin with the simplest falsifiable competitors: no trade, executable-price-only, and simple outcome-trained regularized/state models. A model trained to reproduce a PRISM posterior is a descriptive diagnostic, not an alpha baseline.
5. Posterior uncertainty must be checked against outcome calibration and must account for parameter estimation, serial/cross-market dependence, model selection, and execution uncertainty. A conjugate posterior variance alone is not a trade-risk estimate.
6. More mathematical complexity is not progress by itself. A more elaborate structural, point-process, regime, or Bayesian model may enter only through a new charter and only if it isolates a measurable information mechanism that simpler models miss.

### Benchmark discipline

1. The price-only benchmark is mandatory. At minimum it must use the executable YES/NO ask or a documented, conservative quote proxy at the same decision time.
2. Every PRISM candidate must be compared with a no-trade policy and simpler non-PRISM baselines under identical data, timing, and execution assumptions.
3. A forecast improvement that does not survive fees, spread, fill uncertainty, and adverse selection is not a tradeable improvement.
4. Model selection happens only in training/tuning windows. The chosen specification is frozen before holdout evaluation.

### Evidence and reporting discipline

1. The primary result is net, cost-adjusted, uncertainty-qualified performance versus baseline—not raw hit rate, gross return, demo fill count, or best single run.
2. Effective sample size and required duration are set by the registered power analysis, accounting for market/event correlation. No convenient fixed trade count can substitute.
3. Every green claim must state its cohort, time window, model id, baseline, cost assumptions, and data/fill coverage.
4. Any changed source schema, fee table, connector version, model bundle, universe rule, or replay assumption invalidates the affected claim until rerun.

## 8. Agentic operating workflow

Agents work by role and evidence contract, not by narrative phase ownership. A single worker may perform several roles only when an independent reviewer reruns the frozen artifact and writes the adjudication. No role may self-promote its own result.

| Role | Mandate | May change | Must not do | Required handoff |
|---|---|---|---|---|
| Program director | Maintains truth hierarchy, sequencing, dependencies, and promotion decisions | Status board, backlog, artifact references | Tune a candidate and certify it alone; authorize capital or writes | Epoch decision with evidence links and unresolved risks |
| Data steward | Captures, normalizes, validates, and versions source data | Ingestion, schemas, quality checks, manifests | Alter raw data to repair a result; infer labels without provenance | Dataset + as-of manifest and quality report |
| Quant researcher | States hypotheses and builds model candidates | Feature/model code, charter drafts, training outputs | Touch holdout results while tuning; choose post-hoc metrics | Frozen model bundle, expected mechanism, and ablation plan |
| Execution scientist | Builds replay, fee, latency, fill, and impact assumptions | Simulator and replay specifications | Invent favorable fills; use future quotes; call live order APIs | Deterministic replay results and assumption stress report |
| Independent evaluator | Runs holdouts, baseline comparisons, power checks, and adjudication | Evaluation code, reports, decision records | Modify raw inputs or model bundle during adjudication | Promote/revise/retire report with reproducible command lineage |
| Reliability/risk engineer | Owns connector conformance, state, reconciliation, limits, and safe stop | Read-only connector, ledger, monitoring, incident tests | Define alpha or override model controls | Operational readiness report with fail-closed evidence |
| Governance/documentation reviewer | Ensures claims reflect artifacts and stale claims are demoted | Truth surfaces, linkage checks, release notes | Upgrade strategy status from prose alone | Claim-to-artifact audit |

### Required workflow for every material task

1. Open or update a backlog item with epoch, role, hypothesis/dependency, input artifact ids, output artifact ids, and acceptance test.
2. Work in an isolated branch or clearly bounded change set; never modify frozen raw data or adjudicated outputs.
3. Run the task’s negative tests and integrity checks before handoff.
4. Emit machine-readable output plus a short human explanation of what changed, what did not, and what could invalidate it.
5. An independent role verifies any claimed epoch exit. The program director updates this board only after that verification.
6. Failed results are retained, indexed, and used to update the hypothesis registry; they are never deleted or silently relabeled.

### Cadence after A1 begins

| Cadence | Required activity | Output |
|---|---|---|
| Continuous / every ingest | Schema, timestamp, duplication, gap, and source-lag checks | Data-quality events and updated dataset manifest |
| Per model run | As-of snapshot, model bundle, decision records, and replay result | Immutable experiment directory |
| Weekly | Frozen-cohort evaluation review; source/API/fee drift review; status update only if evidence changed | Weekly alpha evidence digest and delta from prior week |
| Monthly | Independent model-family adjudication and hypothesis-retirement review | Promote/revise/retire register |
| On any connector, data, fee, or schema change | Reconciliation and affected replay rerun before claims continue | Compatibility report and claim invalidation/revalidation record |

## 9. Current blockers, dependencies, and decisions

### 2026-09-05 execution update

**Code base:** A0 exception frozen at `14246344eafd34ae4456f42d4061329fbb3ed4d1` plus the bounded A0 review and A1 capture change set.
**Cohort affected:** A1 seed capture `20260905T023254.129269Z-ac9f61a8`
for event `KXTEMPNYCH-26SEP0423`. The legacy candidate at
`data/remediation/block_b/remediated_resolved_dataset.csv` remains ineligible.

- **Moved:** A0.1 is complete. The retired entrypoints and connector mutation
  methods now fail closed, and
  [`A0_WRITE_SURFACE_AUDIT.json`](alpha-rebuild/A0_WRITE_SURFACE_AUDIT.json)
  records a passing AST/call-graph audit. The disposition procedure covers all
  matching historical run artifacts in
  [`A0_WRITE_SURFACE_INVENTORY.md`](alpha-rebuild/A0_WRITE_SURFACE_INVENTORY.md).
- **A0.2 offline result:**
  [`A0_KALSHI_V2_READONLY_CONFORMANCE.json`](alpha-rebuild/A0_KALSHI_V2_READONLY_CONFORMANCE.json)
  records a passing 10-fixture V2 corpus for markets, orderbook, trades,
  orders, fills, positions, and WebSocket shapes. The connector transport now
  rejects non-GET requests before URL/network construction, uses the documented
  trades query names, and prefers canonical V2 fields/`ts_ms` on the polling
  adapter.
- **A0.2 runtime result:**
  [`A0_KALSHI_V2_RUNTIME_CONFORMANCE.json`](alpha-rebuild/A0_KALSHI_V2_RUNTIME_CONFORMANCE.json)
  records successful authenticated demo REST reads on the configured and
  recommended hosts, complete captured-account pagination, a 154-order / 219-fill
  `order_id` reconciliation with no mismatches, parseable fee fields, and an
  authenticated TLS 1.3 WebSocket subscription followed by an orderbook
  snapshot. Raw account payloads are private mode-0600 files under the
  git-ignored `.openclaw` directory; the reviewable artifact contains only
  schemas, counts, timestamps, hashes, and hashed identifiers. The REST client
  now has an explicit no-auth mode for public probes and refuses to send auth
  headers outside official Kalshi V2 hosts.
- **A0.2 production/error result:**
  [`A0_KALSHI_V2_PRODUCTION_RUNTIME_CONFORMANCE.json`](alpha-rebuild/A0_KALSHI_V2_PRODUCTION_RUNTIME_CONFORMANCE.json)
  records production public market/book/trade reads and redacted protected
  account `401` responses. Production account lifecycle and WebSocket parity
  failed; no credential or account claim was inferred from the public
  user-data timestamp response. Zero venue mutations occurred.
- **A0.2 retry/idempotency result:**
  [`A0_IDEMPOTENCY_AND_RETRY_CONTRACT.json`](alpha-rebuild/A0_IDEMPOTENCY_AND_RETRY_CONTRACT.json)
  passes eight offline scenarios for acknowledged, rejected, proven-unsent, and
  ambiguous future submission outcomes. Every branch permits only read,
  reconcile, halt, manual-review, or fresh-external-gate actions; none permits
  automatic mutation; the command result is frozen in
  [`A0_IDEMPOTENCY_AND_RETRY_VALIDATION.json`](alpha-rebuild/A0_IDEMPOTENCY_AND_RETRY_VALIDATION.json).
  This is a fail-closed design contract, not venue
  idempotency evidence.
- **Moved narrowly:**
  [`A0_CREDENTIAL_SCOPE_EXCEPTION.json`](alpha-rebuild/A0_CREDENTIAL_SCOPE_EXCEPTION.json)
  records direct user authority to use the read/write demo key only through
  enforced read-only surfaces. Its validator prevents the exception from being
  relabelled as a least-privilege pass or from enabling a mutation. The
  independent
  [`A0_INDEPENDENT_REVIEW.json`](alpha-rebuild/A0_INDEPENDENT_REVIEW.json)
  returned `PASS_WITH_EXCEPTION_FOR_A1_PUBLIC_READ_ONLY_DATA_FOUNDATION_ONLY`.
  A0.2 therefore exits only for A1 public REST with `use_auth=False`; A6-A8,
  private production state, operational WebSocket parity, and every mutation
  remain blocked.
- **A1 evidence:**
  [`A1_LEGACY_CANDIDATE_QUALITY_AUDIT.json`](alpha-rebuild/A1_LEGACY_CANDIDATE_QUALITY_AUDIT.json)
  records zero arrival timestamps and zero executable-quote rows for the
  legacy file. It remains historical context, not training, tuning, replay, or
  holdout data.
- **A1 seed capture:**
  [`A1_CAPTURE_SPEC.json`](alpha-rebuild/A1_CAPTURE_SPEC.json) froze selection
  before canonical capture. The retained first attempt documents a payload
  status-semantic mismatch without becoming a cohort. The subsequent immutable
  partition and
  [`A1_SEED_CAPTURE_VALIDATION.json`](alpha-rebuild/A1_SEED_CAPTURE_VALIDATION.json)
  pass the seed gate with 106 successful GETs, 151 canonical records, 50/50
  expected quotes, ten markets, zero crossed quotes, duplicates, contract
  violations, request failures, or raw-hash failures, and no credentials or
  mutations. A1 exit remains `NO_GO`: 32.021176 seconds is below the frozen
  900-second minimum and all ten resolution labels remain unavailable.
- **A1 candidate capture:**
  [`A1_CAPTURE_SPEC_V3.json`](alpha-rebuild/A1_CAPTURE_SPEC_V3.json) selected
  `KXHIGHNY-26SEP05` by its non-price whole-event rule after V2's retained
  no-match failure. [`A1_CANDIDATE_CAPTURE_VALIDATION.json`](alpha-rebuild/A1_CANDIDATE_CAPTURE_VALIDATION.json)
  independently verifies all 2,358 artifacts: 181 snapshots over 1204.820488
  seconds, six markets, 2,354 successful public GETs, 3,245 canonical records,
  1,086 quotes, and zero request/hash/contract/duplicate/crossed-quote failures.
  [`A1_INDEPENDENT_REVIEW.json`](alpha-rebuild/A1_INDEPENDENT_REVIEW.json)
  independently rehashed all 2,358 artifacts and returned `PASS` for capture
  quality but `REVISE` / `NO_GO` for the A1 exit. The separate
  [`A1_SETTLEMENT_APPEND_20260905T195144Z.json`](alpha-rebuild/A1_SETTLEMENT_APPEND_20260905T195144Z.json)
  records a fresh six-contract public settlement check: all transport requests
  passed, but every market was still active and none supplied a label/source/
  timestamp. A1 exit remains `NO_GO` with 0/6 complete labels.
- **A2.0 evidence:**
  [`A2_SEMANTIC_GATE_STATUS.json`](alpha-rebuild/A2_SEMANTIC_GATE_STATUS.json)
  returns `BLOCKED_NONINDEPENDENT_REVIEW` with a `REVISE` verdict and no
  promotion effect. It is a pre-A2 truth-repair assessment, not an A2 epoch
  start.
- **Invalidations:** connector code changed to hard-disable mutations, construct
  documented signing headers, separate authenticated from unauthenticated
  public probes, allowlist credential destinations, and add a bounded
  subscription-only WebSocket probe. This invalidates no positive
  alpha/evaluation claim because none exists. Private A0 response captures were
  added, but no eligible raw-data partition, fee model, strategy, or evaluation
  result changed; existing legacy demo/live runs remain chronology only.
- **Verification:** the independent A0 reviewer verified all frozen hashes,
  four offline validators, 27 targeted tests, and the then-current 95-test full
  suite. The A1 partition independently revalidates every raw/artifact hash and
  recomputes the same seed-quality result. The post-A1 static write-surface
  audit passes across 269 Python files with zero findings/relay edges and all
  three mutation names still fail-closed. Focused A1/settlement/conformance
  tests pass and the current full suite passes 107 tests. Test-only
  timestamp/lockfile changes are restored.
- **Next blocker:** the candidate records `2026-09-12T14:00:00Z` as its
  `expiration_time`. After that, rerun the public-only settlement collector,
  require all six source/timestamp-backed labels, freeze the combined
  manifest/quality report, and obtain a fresh independent A1 review. A2.0
  remains closed until that gate passes.
- **A1 V2 retry evidence:** V2's discovery response at `2026-09-05T19:07:38Z`
  contained only New York daily-high events outside its four-hour window, so it
  retained an immutable `SELECTION_RULE_NO_MATCH` artifact rather than selecting
  by price or relaxing the frozen rule in place. V3 preserves the raw failure,
  uses the identical unauthenticated/read-only and 900-second contracts, and
  changes only the maximum permitted close horizon to 12 hours. V3 must start
  from the committed clean tree before it can create a candidate partition.
- **Fresh venue evidence:**
  [`A0_KALSHI_V2_RUNTIME_CONFORMANCE_20260905T1935Z.json`](alpha-rebuild/A0_KALSHI_V2_RUNTIME_CONFORMANCE_20260905T1935Z.json)
  records a fresh GET/subscribe-only run. Demo REST, 154-order/219-fill
  reconciliation, dedicated-host WebSocket subscription, public `404`, and
  production public reachability pass. The configured key still has `read` and
  `write` scopes, and no authenticated production lifecycle is available; A0
  operational exit remains `NO_GO`.
- **Pilot authority:**
  [`A7_PILOT_AUTHORIZATION_STATUS.json`](alpha-rebuild/A7_PILOT_AUTHORIZATION_STATUS.json)
  records the user's authorization to progress, but intentionally does not
  activate a write boundary or fabricate its five missing risk parameters.

| ID | Blocker or dependency | Owner role | Current disposition | Release condition |
|---|---|---|---|---|
| AR-001 | The historical backtest is not time-causal/execution-faithful | Quant researcher + independent evaluator | **BLOCKING A3–A5** | New chronological walk-forward specification and audited replay replace it for all promotion claims |
| AR-002 | No complete canonical point-in-time market/label dataset or as-of manifest | Data steward | **IN PROGRESS — CAPTURE QUALITY INDEPENDENTLY PASSES; 0/6 LABELS, COMBINED-COHORT REVIEW BLOCK A1 EXIT** | Complete combined manifest, quality report, and reproducible event/quote/resolution cohort |
| AR-003 | No demonstrated information source beyond market price | Quant researcher | **BLOCKING ALPHA** | Pre-registered incremental calibration and economic evidence versus price-only baseline |
| AR-004 | Live decision defaults are not bound to a historical research artifact | Quant researcher + reliability/risk engineer | **BLOCKING A6+** | Frozen model bundle and required artifact linkage, with fail-closed rejection of defaults/missing lineage |
| AR-005 | Legacy heuristic launchers and bypass-audit blind spots | Reliability/risk engineer | **CONTAINED; ALL WRITES REMAIN BLOCKED BY PROGRAM STATE** | Retired/non-executable launchers, AST/call-graph audit, and fail-closed connector stubs are in place; any future re-enablement requires a new reviewed source change after all gates and explicit user authority |
| AR-006 | Kalshi current API/order-lifecycle compatibility is unverified | Reliability/risk engineer | **FRESH DEMO READ EVIDENCE / LEAST PRIVILEGE FAILS; PRODUCTION AUTH ABSENT; A6+ BLOCKED** | Production-scoped credential plus independently reviewed production account/WebSocket conformance before A6 or any later operational claim |
| AR-007 | Cost, queue, latency, partial-fill, and adverse-selection model absent | Execution scientist | **BLOCKING A4+** | Audited replay spec with stress ranges grounded in captured market data |
| AR-008 | Pilot authority, data entitlements, credential scope, and capital/risk envelope are external decisions | User | **AUTHORITY RECORDED / ACTIVATION LOCKED** | A0–A6 green plus explicit capital/loss limit, permitted markets, write boundary, credential environment, and emergency-stop authority |
| AR-009 | DOG×PRISM work is not relevant to the current alpha proof and remains stood down | Program director | **DEFERRED** | Explicit reauthorization and an independently justified contribution to the alpha chain |
| AR-010 | The current PRISM observation model and parameter semantics are not yet justified for prediction-market microstructure | Quant researcher + independent evaluator | **BLOCKING A2–A5** | A2.0 semantic review passes and the ensuing model earns outcome-based incremental evidence versus executable price |

## 10. Economic Viability Mastery Track

### Falsifiable opportunity thesis

Prediction markets may contain exploitable frictions because their participant mix, market design, information-release cadence, and liquidity are not the same as those of mature institutional markets. That proposition is a **research hypothesis**, not evidence of a free edge. PRISM has no measured participant-class dataset and must not infer an institutional-flow absence from an order book or a few trades.

The working target is narrower and falsifiable: identify a decision-time signal or an executable cross-contract discrepancy that produces a conservative positive lower confidence bound on net value *after* market price, fees, spread, queue position, fills, latency, and adverse selection. The price-only/no-trade baselines remain mandatory. The public [Kalshi API](https://docs.kalshi.com/welcome) exposes orderbook and trade information sufficient to construct the data foundation. A recent large-sample [Kalshi calibration study](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7355520) reports a strong aggregate price baseline; its authors disclose Kalshi employment, so it is a useful challenge benchmark rather than independent confirmation. Together these facts make empirical discrimination—not an assumption of broad inefficiency—the sensible route.

### Creative milestone portfolio

| ID | Exploration | Hypothesis to falsify | Required evidence before any promotion | Early kill condition |
|---|---|---|---|---|
| EV-0 | **Economic measurement spine** | An apparent opportunity can be measured with an as-of quote, rule, fee, external-input, and future label lineage | A1 cohort with complete event/quote/trade/resolution records, explicit gaps, and a market-by-market economics panel | Any missing decision-time input, label provenance, or executable quote demotes the observation to abstention |
| EV-1 | **Information-release atlas** | A narrow class of markets reacts measurably but not instantly to a named public release | A2 charter mapping each market to resolution source, public source, release cadence, availability/arrival timestamps, and a pre-release price-only benchmark | The public input is unavailable or arrives no earlier than the market move, or the effect vanishes after the executable-price control |
| EV-2 | **Weather nowcast residuals** | Timestamped official forecast revisions contain incremental information for weather contracts beyond the current executable price | Frozen weather-source archive, forecast-vintage reconciliation, calibration/ablation against price-only, and held-out net economics | No incremental calibration/log-loss value or no conservative net edge after costs and execution stress |
| EV-3 | **Event-structure geometry** | Logically linked threshold/bucket contracts temporarily violate executable monotonicity, partition, or cross-event consistency bounds | Rule-validated payoff graph, fee-aware executable bounds, synchronized as-of books, and replayed queue/fill outcomes | A discrepancy cannot be locked after spreads/fees, rests too briefly to execute, or correlates with stale/asynchronous data |
| EV-4 | **Attention and behavioral regimes** | Recurrent calendar, horizon, or low-attention regimes create stable forecast residuals rather than merely wider spreads | Pre-registered regime definitions, clustered chronological holdouts, capacity accounting, and comparison to simple outcome-trained baselines | The effect is a single regime/event artifact, disappears under clustering, or is absorbed by transaction costs |
| EV-5 | **Liquidity-resiliency / maker economics** | Book replenishment, cancellation, and trade-sign patterns predict a passive fill whose expected value exceeds adverse selection | Message-quality orderbook history, fill-probability model, adverse-selection benchmark, and cancellation/latency stress | Spread capture is offset by adverse selection, queue uncertainty, cancellation risk, or unavailable orderbook history |
| EV-6 | **Resolution-provenance edge screen** | A market whose named authoritative source has a predictable, time-stamped release can be forecast before the price fully incorporates it | Source-to-rule parser, archived release timestamps, independent resolution audit, and price-only residual test | Rule/source ambiguity, inaccessible timing, or post-release leakage; ambiguous markets are excluded rather than traded |
| EV-7 | **Portfolio and capacity reality check** | Individually valid edges survive correlation, exposure concentration, and finite available depth | Correlated-event exposure model, capacity curve, tail-loss stress, and an independent rerun | Net benefit disappears at the smallest realistic scale or concentrates in one event family |

### Current clear path and sequencing

The clearest present path is **not** a live microstructure trade. It is the combination of EV-0 with the two best-identified candidate families: EV-2 weather nowcast residuals and EV-3 event-structure geometry. The new A1 candidate is deliberately a New York daily-high weather event, where externally timestamped forecast vintages and an ordinal threshold structure can later make both hypotheses testable. Kalshi documents public market data and orderbook/trade APIs; the board's A1 capture records their arrival-time limitations explicitly.

The ordered action now is: (1) retain the independently reviewed candidate; (2) after its recorded expiration, append only source/timestamp-backed public labels using the write-once collector; (3) freeze and independently review the combined cohort; then (4) start A2.0/EV-1 with a source-and-rule atlas before any feature/model work. EV-2 through EV-7 are exploration queues, not permission to skip A1/A2.0, submit orders, or declare alpha.

### Economic viability scorecard

| Dimension | Current state | What changes it |
|---|---|---|
| Existence of a plausible mechanism | **HYPOTHESES REGISTERED** | A frozen, time-causal hypothesis with an observable information mechanism |
| Data adequate to test net economics | **NO** | A1 exit with complete labels and an independently reviewed canonical cohort |
| Incremental forecast value vs. executable price | **UNTESTED** | EV-2/EV-4/EV-6 held-out calibration and ablation evidence |
| Executable relative-value opportunity | **UNTESTED** | EV-3 rule-valid, fee-aware bound violations that survive replay |
| Fill-adjusted expected value / capacity | **UNTESTED** | EV-5/EV-7 fill, adverse-selection, and capacity evidence |
| Trading viability | **NO-GO** | All A0–A6 gates and explicit user authorization; no single EV milestone suffices |

## 11. Promotion, revision, and retirement rules

### Promote a candidate only when all are true

1. Its hypothesis and evaluation plan were frozen before held-out data was examined.
2. Its forecasts are calibrated and demonstrate incremental value over the executable market-price baseline across the defined eligible cohort.
3. Its net results remain favorable under conservative, data-grounded fee, spread, latency, fill, and adverse-selection assumptions.
4. Its effect is not confined to a single market, event, narrow liquidity pocket, or unregistered parameter choice unless the charter explicitly limits the strategy to that stable niche and the holdout supports it.
5. The result meets pre-registered uncertainty/power criteria and survives independent rerun.
6. The full model/data/decision/replay lineage is immutable and complete.
7. Reliability controls and current API compatibility are green for the relevant read-only/shadow stage.
8. Its A2.0 model-semantics specification remains supported: no material prior, likelihood, parameter, or information-mechanism assumption has failed without the candidate being revised and re-evaluated.

### Revise a candidate when

- forecasts add information but fail calibration, cost, capacity, or execution robustness;
- an identified data or simulator assumption is testable and the registered result is explicitly labelled provisional; or
- a market-specific niche shows promise but lacks sufficient independent evidence.

Replacing a likelihood, changing the interpretation or strength of a prior/pseudo-count, adding a correction stage, or changing how market price and flow are conditioned is a new model family—not a parameter tweak. It requires a new A2.0 review, model id, and evaluation window.

A revision starts a new model id and evaluation window. It may not inherit the old candidate’s status.

### Retire a candidate or model family when

- it fails its primary held-out net metric or cannot beat the price-only/no-trade baseline after costs;
- apparent gains disappear under reasonable data/fee/fill/latency stress;
- it depends on leakage, inaccessible features, unstable source semantics, or non-reproducible preprocessing;
- its posterior assumptions cannot be empirically calibrated; or
- its claimed observation model cannot distinguish outcome information from endogenous market activity, or cannot show residual value beyond executable price; or
- the mechanism is indistinguishable from hindsight or selection bias.

Retirement is a successful research outcome. The artifact remains in the hypothesis registry and prevents the same claim from re-entering under a renamed strategy without new evidence.

## 12. Immediate ordered backlog

These are not interchangeable. Later work must not start merely because it is easier to demonstrate.

1. **A0.1 — COMPLETE (2026-09-05).** The inventory, retired-launcher dispositions, connector fail-closed stubs, and AST/call-graph check are recorded under `docs/project-plan/alpha-rebuild/`. The former regex-only audit is replaced.
2. **A0.2 — COMPLETE FOR A1 PUBLIC READ-ONLY ENTRY UNDER EXCEPTION (2026-09-05).** Fixture/demo evidence, production public reads plus protected `401` evidence, the fail-closed exception validator, and independent review pass. Venue least privilege remains waived rather than passed; production account/WebSocket compatibility and all operational/write gates remain blocked.
3. **A1.1 — IN PROGRESS; CAPTURE QUALITY INDEPENDENTLY PASSES / EXIT NO-GO.** The canonical contract, V3 capture spec, immutable raw/event/quote/resolution/as-of artifacts, offline validator, and independent review now exist. The 1204.820488-second candidate meets duration. A fresh public settlement append retained 0/6 labels because all markets are active; after the recorded 2026-09-12T14:00:00Z expiration, append complete labels, freeze a combined cohort, then obtain a new independent review.
4. **A1.2 — BASELINE AUDIT COMPLETE; CANONICAL CAPTURE IN PROGRESS.** The legacy resolved-posterior file remains ineligible. Only the new A1 public-data partitions may enter the eventual frozen cohort; do not tune a strategy.
5. **A2.0.1 — PRE-A2 BLOCKING PACKET COMPLETE; EPOCH NOT STARTED.** The semantics/rejection packet shows that the current Beta–Binomial trade-flow interpretation and structural surrogate are candidates to test, not assumptions to preserve. Activate only after A1 passes.
6. **A2.0.2 — A1 INDEPENDENT REVIEW COMPLETE; SEMANTIC REVIEW PENDING.** The independent candidate review returned `PASS` for capture quality and `REVISE` / `NO_GO` for A1 exit because labels are absent. An A2.0 semantic reviewer remains pending until a frozen labelled A1 cohort exists.
7. **A2.1 — Publish the first research charter.** Select one narrowly defined market class and horizon, state the information mechanism, define price-only/no-trade baselines, declare all costs, and register train/tune/holdout/power rules before modelling.
8. **A2.2 — Implement the outcome-based benchmark suite.** The baseline must use the same as-of data and executable price semantics as every PRISM candidate. Include no-trade, executable-price-only, and simple outcome-trained non-PRISM models; no final-posterior or model-price entry fallback is permitted.
9. **A3.1 — Re-express PRISM as an empirically testable model family.** Make priors, correction stages, feature mappings, pseudo-count strength, likelihood choice, and uncertainty calibration explicit, versioned, and ablatable. Add complexity only to test a specific residual information mechanism. If a component cannot add measurable value over baseline, retire it.
10. **A4.1 — Implement deterministic event-time replay and simulated ledger.** Include fee schedule versioning, queue/partial-fill/cancel rules, latency, market pause, order idempotency, and adverse-selection stress. Validate against real historical order/quote sequences where available.
11. **A5.1 — Run the first independent walk-forward adjudication.** Freeze candidates before holdout, calculate forecast and economic metrics, compare with all baselines, and issue a single promote/revise/retire result.
12. **A6.1 — Build shadow parity only if A5 earns it.** Feed the same frozen model bundle through read-only live data, log every abstention and candidate, reconcile against replay, and treat divergence as an engineering blocker—not as a reason to relax the model.
13. **EV-0.1 — DATA CAPTURE + INDEPENDENT REVIEW COMPLETE / LABEL+COMBINED-REVIEW WAIT.** The 1204.820488-second public capture is immutable and independently rehashed. The append-only settlement collector is implemented and its first six public GETs confirm no labels yet; preserve raw/source/arrival lineage and defer all economic inference until a labelled combined cohort receives a fresh review.
14. **EV-1.1 — QUEUED AFTER A1 EXIT.** Create the source-and-rule atlas, then select between weather nowcast residuals and event-structure geometry using a pre-registered information mechanism rather than apparent spread or PnL.
15. **A7.0 — USER AUTHORITY RECORDED / ACTIVATION LOCKED.** The authority record exists; after A0–A6 are green, obtain the capital/loss limit, permitted markets, write boundary, credential environment, and emergency-stop authority before preparing any order-capable pilot packet.

## 13. Preserved infrastructure controls

The following are retained as prerequisites and must remain green, but are deliberately not represented as alpha progress:

- Phase 19 persistence, reconciliation, adversarial, restart, and contention evidence.
- Router/schema isolation, secret handling, and fail-closed behavior.
- Paper-mode signal eligibility, theorem-assumption mapping, execution-gating, risk-throttle, and monitoring-invariant contracts.
- Paper-mode artifact-requirement contract: deterministic posterior → decision → paper-execution lineage, payload hashes, immutable retention, and current-truth/demotion metadata.
- Credential-free paper-mode contract-bundle runner covering B1–B7 and emitting one PASS/FAIL artifact; a PASS remains control evidence only.
- `docs/project-plan/VERIFICATION_MATRIX.md` for exact existing control verification.
- `docs/project-plan/PERSISTENCE_CONTENTION_CHECKLIST.md` for state-hardening command lineage.
- `docs/project-plan/HISTORICAL_PACKET_SUPERSESSION_2026-04-28.md` for chronology and demoted stale packets.

The legacy contract backlog is no longer the program’s alpha roadmap. It is a supporting-controls register. A passing paper-mode contract does not satisfy any epoch exit above unless it directly supplies the required alpha evidence.

## 14. Status update protocol

Every update to this board must include:

1. Date, code revision, artifact ids, and exact cohorts affected.
2. What moved state and which gate rule was satisfied or failed.
3. What did **not** become proven.
4. Changes to data source, API, fee, model, execution, or risk assumptions that invalidate prior results.
5. The next blocker in dependency order.

Never update this board merely because a new document exists, an agent completed a task, a demo order filled, or a test passes. Update it only when an evidence-backed gate state changes.

## 14. Current conclusion

PRISM’s realistic opportunity is to become a disciplined market-decision research and operating framework. Its present mathematical core is a candidate model family, not a validated theory of prediction-market information. Whether any version can become a trading strategy is an open empirical question, not a software-completion question.

The first months of work are therefore designed to make failure cheap, visible, and final if the model has no incremental edge. If the model survives the full proof chain, the same artifacts will support an honest, tightly bounded pilot request. Until then, the correct posture is **deep research, strict containment, and no trading claim**.
