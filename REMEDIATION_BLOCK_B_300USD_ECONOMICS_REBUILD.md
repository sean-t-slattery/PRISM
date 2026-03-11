# REMEDIATION BLOCK B — $300 Economics & Risk Rebuild (Paper-Only)

## Scope
This rebuild re-underwrites the $300 deployment assumptions for Block B only (economics/risk), with explicit handling for:
- fees and slippage,
- contract-price realism,
- position sizing and concurrency,
- reserve and stop rules,
- whitelist-family viability under realistic friction.

No code changes were made.

---

## 1) Re-underwritten economic model

### Capital frame
- **Starting capital:** $300 (static for policy underwriting)
- **Reserve floor:** $180 minimum cash un-deployed
- **Normal deployment target:** up to $60 (4 x $15)
- **Hard deployment ceiling:** $120

### Contract-price handling (realistic)
Binary contracts are handled in **$0.01 ticks** with integer shares only:
1. Round candidate price to nearest executable cent tick.
2. Compute shares = floor(target_notional / tick_price).
3. Recompute effective notional = shares × tick_price.
4. Reject trade if shares < 1.

This prevents paper assumptions from using non-executable fractional prices or shares.

### Friction model (explicit)
Assume per-side friction of:
- **Fee:** 10 bps
- **Slippage:** 15 bps

So round trip is:
- **50 bps total** (0.5%)
- Friction dollars ≈ 0.005 × round-trip notional

For expected-value gating:
- Only allow entries where modeled gross edge exceeds friction buffer (**> 50 bps**).

### Realization paths
Use two PnL realization paths in paper underwriting:
- **Path A — Mark-to-exit:** exit prior to resolution using executable price minus slippage.
- **Path B — Hold-to-resolution:** settle at {0,1} if no reasonable exit liquidity.

Any family relying mostly on Path A is downgraded if depth is inconsistent.

---

## 2) Position sizing & risk controls

### Price-band sizing
- **Soft band (0.05–0.95):** $15 target notional.
- **Micro band ([0.01,0.05) U (0.95,0.99]):** $7.50 target notional, single-order mode only.
- **Per-position hard cap:** $30.

### Concurrency and concentration
- Max open positions: **4**
- Max per whitelist family: **2** (default), but downgraded families tightened to **1**
- If 3 positions already open, 4th entry allowed only in soft band.

### Drawdown containment
- Daily loss stop: **-$18** (~6% of capital)
- Weekly loss stop: **-$36** (~12% of capital)
- After 3 consecutive net losses: halve next target notional until recovery
- Stress mode (spread/depth deterioration): reduce max concurrent to **2**

---

## 3) Sensitivity table (post-friction economics at $300)

Assume a representative trade notional of $15 in soft band.

| Case | Gross edge (bps) | Round-trip friction (bps) | Net edge (bps) | Net $/trade on $15 | Comment |
|---|---:|---:|---:|---:|---|
| Bear | 40 | 50 | -10 | -$0.015 | Fails gate; do not trade |
| Base | 75 | 50 | 25 | +$0.0375 | Tradable but thin margin |
| Better | 100 | 50 | 50 | +$0.075 | Acceptable only with fill discipline |
| Strong | 150 | 50 | 100 | +$0.15 | Robust for small bankroll |
| Stress slippage | 75 | 80 | -5 | -$0.0075 | Becomes non-viable under depth stress |

### Key sensitivity implication
At $300, viability is **first-order sensitive to realized slippage**. A move from 15 bps to ~30 bps per side can erase expected edge for most borderline setups.

---

## 4) Whitelist-family viability reclassification

Re-evaluated per family under explicit friction + liquidity realism:

- **sports_nba_player_points:** **FRAGILE** (selective viable windows)
- **sports_nba_spread:** **NOT_VIABLE** (post-friction edge frequently erased)
- **sports_nba_total_points:** **FRAGILE** (tradable with strict timing/filters)
- **sports_nba_player_assists:** **NOT_VIABLE** (small-ticket microstructure drag too high)

Interpretation:
- No family qualifies as fully “VIABLE” at $300 without stronger liquidity/quality filters.
- Restricted deployment can still operate, but expected performance stability is weak and path-dependent.

---

## 5) Underwriting decision

**Portfolio-level status: FRAGILE / CONDITIONAL OPERATION ONLY**

Proceed only if all are true:
1. Expected edge buffer > 50 bps after conservative modeling,
2. Soft-band pricing available,
3. Reserve floor ($180) maintained,
4. No active stress-mode triggers,
5. Family-specific concurrency caps respected.

Otherwise classify as **paper non-viable for live scaling** under $300.
