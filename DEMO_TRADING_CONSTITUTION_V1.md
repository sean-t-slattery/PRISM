# DEMO_TRADING_CONSTITUTION_V1

**Status:** Draft for user approval  
**Scope:** Kalshi Demo environment only  
**Capital Base:** **$300.00** (fixed denominator; shared-capital composite mode)  
**Derived from dashboard artifacts:** `dashboard_overhaul/data/strategy_registry.json`, `dashboard_overhaul/data/strategy_pnl_matrix.json`, `dashboard_overhaul/data/pnl_modes.json`, `dashboard_overhaul/data/capital_allocator.json`, `dashboard_overhaul/data/trade_outcome_reconciliation.json`, and backend/frontend route mappings.

---

## 1) Purpose and mandate

This constitution governs autonomous demo trading execution using the strategy universe shown in the PRISM dashboard. It is designed to:
- preserve strict fail-closed behavior,
- enforce hard capital/risk limits,
- prefer lifecycle correctness over throughput,
- keep clear separation between demo and production environments.

No production authorization is implied.

---

## 2) Canonical strategy universe

### 2.1 Eligible strategy set
A strategy is tradable only if all are true:
1. present in `strategy_registry.json`,
2. `operable_now == true`,
3. `placement_eligibility == ELIGIBLE_MONITORED_RESTRICTED_GO`,
4. not retired/quarantined/research-only,
5. present in `strategy_pnl_matrix.json` with `status == HAS_DATA`.

### 2.2 Initial strategy characteristics from dashboard
- registry size: 150 strategies
- all currently operable and `HAS_DATA`
- all positive realized PnL in matrix snapshot
- win-rate distribution includes non-identical values (not single-point overfit signature)

---

## 3) Capital accounting and risk budget

### 3.1 Capital mode
- **PnL mode:** cumulative
- **Capital mode:** shared_capital_composite
- **PnL calc path:** composite - fees - leakage_guardrail_cost
- **ROI denominator:** fixed $300.00

### 3.2 Hard limits (enforced)
- Max deployable capital at any instant: **$120** (40% of base)
- Max reserved capital at any instant: **$30** (10% of base)
- Max per-order notional: **$20**
- Max per-market net exposure: **$60**
- Max per-strategy allocated exposure: **$30**
- Max concurrent open positions: **30**
- Max daily realized loss stop: **-$25**
- Max rolling peak-to-trough drawdown stop: **-$40**

### 3.3 Circuit breakers
Trip immediate trading halt if any occurs:
- daily loss stop breached,
- drawdown stop breached,
- unresolved non-flat position after emergency unwind,
- gate mismatch or boundary ambiguity,
- reconciliation integrity failure.

---

## 4) Strategy selection and weighting policy

### 4.1 Selection logic
For each run window, rank eligible strategies by composite score:
- 50% normalized realized_pnl_usd,
- 30% normalized win_rate_pct,
- 20% normalized trade count coverage.

### 4.2 Portfolio construction
- Select top **N=20** by score (or fewer if market opportunities sparse).
- Enforce diversification across parameter buckets (t/u/v/pc).
- Side balance guardrail: YES-vs-NO gross notional imbalance must stay within **20%** of total deployed notional.

### 4.3 Exclusion conditions
A strategy is temporarily excluded if in trailing 30 closes:
- win_rate < 50%, or
- realized_pnl_usd <= 0, or
- 3 consecutive losing closes.

Re-entry requires two successful closes post-cooldown.

---

## 5) Market and execution policy

### 5.1 Market eligibility
A market is tradable only if all are true:
- active/open status,
- executable two-sided depth available for planned quantity,
- spread and depth satisfy ladder constraints,
- no stale timestamp anomaly,
- no unresolved leakage/quality incident.

### 5.2 Order policy
- **Order type:** limit only
- **TIF:** immediate_or_cancel
- No market orders
- Quantity must satisfy both entry depth and planned exit depth checks

### 5.3 Position lifecycle
Default lifecycle is **entry + immediate flatten**.
No discretionary hold unless explicit policy amendment approved.

---

## 6) Truth and reconciliation policy

Truth hierarchy for state adjudication:
1. fills
2. positions
3. write acknowledgments
4. user_data_timestamp
5. get_order (advisory; may lag/404)

A cycle is considered successful only if:
- filled-entry evidence exists,
- flatten attempt executes against acquired quantity,
- final position resolves to flat (or explicit safe-stopped de-risk state).

---

## 7) Error handling and edge-case handling

### 7.1 Auth/boundary errors
- 401/403/auth-signing failure => immediate halt, no retries.
- env mismatch (demo/prod ambiguity) => immediate halt.

### 7.2 API reliability errors
- 429 => bounded backoff with jitter; max 3 attempts.
- 5xx/network timeout => bounded retry; max 2 attempts; then pause lane.

### 7.3 Lifecycle inconsistencies
- `get_order` 404 with fill evidence present:
  - treat as surface inconsistency,
  - reconcile via fills + positions,
  - continue only if final state is coherent.

### 7.4 Partial fill handling
- Sell only acquired quantity.
- If residual remains after sell attempt:
  - escalate price ladder within slippage caps,
  - max 3 unwind attempts,
  - if unresolved => halt and incident.

### 7.5 No-candidate handling
- If no fillable candidate exists, **do not force entries**.
- Record safe-stop reason and continue to next cycle window.

### 7.6 Websocket degradation
- Websocket unavailable is non-fatal if REST truth surfaces remain coherent.
- If both websocket and REST reconciliation degrade => halt.

---

## 8) Governance and reporting

Per run/cycle, record:
- selected strategy and ranking reason,
- market candidate details,
- order payloads, IDs, and fills,
- fees/slippage/latency/fill ratio,
- post-cycle position and flatness verdict,
- any anomaly + resolution path.

Daily operator report includes:
- realized PnL, ROI, drawdown,
- win/loss/breakeven/canceled/invalidated,
- blocked trades and reasons,
- top failure modes,
- strategy inclusions/exclusions and rationale.

---

## 9) Activation controls

Autonomous trading is permitted only when all are true:
- `KALSHI_ENV=demo`
- write gate enabled explicitly for session
- approval token validated
- constitution version hash logged in run metadata

Any failed precondition => fail-closed, no writes.

---

## 10) Amendment policy

Any change to:
- capital/risk limits,
- strategy ranking rules,
- position lifecycle,
- error/stop behavior,
requires explicit user approval and version bump (`V1 -> V1.1`, etc).

---

## 11) Immediate operating profile after approval

Starting profile:
- Demo only
- Shared-capital composite accounting
- $300 fixed base
- Top-20 scored strategies, diversified buckets
- Strict IOC limit-entry + immediate flatten
- Hard stops and fail-closed controls active

This profile is intentionally conservative for autonomous execution quality.
