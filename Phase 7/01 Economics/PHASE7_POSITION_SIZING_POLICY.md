# PHASE7_POSITION_SIZING_POLICY

## Scope
Applies to restricted-go, whitelist-only placement under a $300 capital base.

## Sizing Rules
1. Base position notional = **$15**.
2. If price is in [0.05, 0.95], use full base notional.
3. If price is in [0.01, 0.05) or (0.95, 0.99], apply micro-band haircut:
   - allowed notional = **$7.50** max.
4. Per-position hard ceiling = **$30**.

## Share Count Conversion
For entry price p:
- target_shares = floor(target_notional / p)
- effective_notional = target_shares x p

Reject order if target_shares < 1.

## Portfolio Concurrency Limits
- Max open positions = **4**
- Max total deployed = **$120**
- Max per family simultaneously = **2** (to avoid family concentration)
- If three positions already open, fourth may only be opened in soft price band [0.05, 0.95].

## Risk Gates
- No averaging down beyond per-position hard cap.
- No same-market duplicate entries.
- Cancel placement if projected round-trip friction exceeds modeled edge buffer.

## Operational Notes
This policy prioritizes survivability and controlled turnover over return maximization. It is intentionally conservative due to small capital and non-trivial friction drag.