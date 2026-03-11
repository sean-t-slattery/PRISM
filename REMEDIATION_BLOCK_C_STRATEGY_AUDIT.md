# REMEDIATION BLOCK C — Strategy Audit (Paper-Only)

## Objective
Replace the legacy Stage7 threshold-only strategy set with a materially distinct, auditable strategy library that is consistent with:

- Block B remediated resolved dataset (`data/remediation/block_b/remediated_resolved_dataset.csv`),
- $300 bankroll economics and exposure rules from Block B,
- explicit fee/slippage sensitivity,
- support depth checks,
- context transfer checks.

No code changes are performed in this block; this document defines implementation-ready specifications and governance decisions.

---

## A. What is broken in legacy Stage7

### Observed legacy behavior
Current Stage7 research/backtest (`src/prism_director/stage7/research_pipeline.py`, `backtest.py`) is dominated by simple directional threshold families:

- `threshold_dir_0.02`
- `threshold_dir_0.05`
- `threshold_dir_0.10`
- `threshold_dir_0.15`

In the reference run (`runs/STAGE3C_20260306T054554Z/stage7_research/STRATEGY_COMPARISON_TABLES.csv`), all threshold strategies generated `n_trades=0`, making them empirically uninformative.

### Core deficiencies
1. **Single-axis decisioning**: signal only uses `p_final` around 0.5 threshold.
2. **No uncertainty normalization**: posterior interval width ignored.
3. **No depth/support gate**: no minimum-support logic by regime/context.
4. **Weak friction realism**: fee/slippage only parameterized, not stress-tested.
5. **No transfer validation**: no explicit context-shift checks.

---

## B. Block B economics constraints (binding)

Applied from Block B artifacts:

- Capital base: **$300**
- Reserve floor: **$180**
- Typical deployment: **$60** (4 x $15)
- Hard deployment ceiling: **$120**
- Max concurrent positions: **4** (stress mode: 2)
- Friction baseline (round trip): **50 bps** total
  - fee: 10 bps per side
  - slippage: 15 bps per side
- Entry EV gate: require gross edge > 50 bps

All candidate families must be scored under baseline + stress friction.

---

## C. New strategy-family design principles

A candidate family is eligible only if it is:

1. **Materially distinct** from threshold-only directional logic,
2. **Repo-native implementable** in Stage7 pipeline style,
3. **Auditable** via per-trade decomposition fields,
4. **Support-aware** (minimum sample depth at decision context),
5. **Transfer-aware** (out-of-context performance checked before promotion).

---

## D. Standard audit harness for all new families

Each family must emit the same per-trade audit columns:

- `strategy_family`, `strategy_id`, `market_id`
- `decision_context_key` (e.g., source_kind/model_version/prob_bucket)
- `signal_raw`, `signal_norm`, `uncertainty_width`
- `predicted_edge_bps_gross`, `friction_bps_assumed`, `predicted_edge_bps_net`
- `support_n_context`, `support_pass`
- `transfer_fold_id`, `transfer_pass`
- `entry_price_assumed`, `payout`, `pnl_net`

And summary metrics:

- trades, hit rate, pnl_sum, pnl_mean
- expected vs realized net edge
- support coverage ratio
- transfer degradation ratio (OOD / ID)

---

## E. Fee/slippage sensitivity specification

Each strategy result must be evaluated over this friction grid (round-trip bps):

- **30 bps** (optimistic)
- **50 bps** (Block B baseline)
- **80 bps** (stress)
- **120 bps** (severe stress)

Promotion eligibility requires:

- non-negative median net PnL at 50 bps,
- no catastrophic collapse at 80 bps (defined as >75% drop in expected net edge or persistent negative net expectancy).

---

## F. Support depth check specification

For every candidate decision, require all:

1. `support_n_context >= 12` (minimum resolved exemplars in matching context bucket),
2. at least 2 positive and 2 negative labels in support context over rolling historical window,
3. interval-width quantile bucket populated (avoid single-point buckets).

If failed, action is forced to HOLD with reason code (`LOW_SUPPORT_CONTEXT`, `LOW_LABEL_DIVERSITY`, etc.).

---

## G. Context transfer check specification

Use blocked evaluation by context key:

- ID contexts: seen in calibration subset
- OOD contexts: held-out by one or more context dimensions (`source_kind`, `model_version`, posterior-width regime)

Transfer gate:

- `OOD_net_edge / ID_net_edge >= 0.60` and
- OOD hit-rate drop <= 15 percentage points

Failing strategies are not promotable (revise/quarantine).

---

## H. Family-level status decisions

Decisions are provided in:

- `REMEDIATION_BLOCK_C_PROMOTE_REVISE_QUARANTINE_RETIRE.csv`

Summary:

- **Promote**: EA-USZ, LQ-GATED, CTS-BAG
- **Revise**: KELLY-LITE, META-BLEND
- **Quarantine**: MR-SPREAD-FADE
- **Retire**: legacy threshold-only family set

---

## I. Failure-mode notes to carry forward

1. **Class imbalance risk** (YES label scarcity) can inflate naive NO-biased strategies.
2. **Friction fragility**: small edge systems become negative quickly above 50–80 bps.
3. **Context leakage risk** if transfer folds are not strictly blocked by context key/time.
4. **Support illusion**: global N adequate but context-local N insufficient.
5. **Execution realism gap**: results sensitive to synthetic fill assumptions.

---

## J. Repo-native implementation map (for next execution block)

Planned code targets (not implemented in this paper block):

- `src/prism_director/stage7/strategy_families_v2.py`
- `src/prism_director/stage7/strategy_audit_v2.py`
- `src/prism_director/stage7/research_pipeline.py` (wire new family registry)

Expected outputs per run:

- `runs/<run_id>/stage7_research/STRATEGY_LIBRARY_V2_BACKTEST.csv`
- `runs/<run_id>/stage7_research/STRATEGY_LIBRARY_V2_COMPARISON.csv`
- `runs/<run_id>/stage7_research/STRATEGY_LIBRARY_V2_AUDIT.json`

This preserves existing Stage7 artifact conventions while adding transparent auditability.