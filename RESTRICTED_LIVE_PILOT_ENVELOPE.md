# RESTRICTED_LIVE_PILOT_ENVELOPE

## Restricted live envelope used
- production env only
- explicit live-write gate (`KALSHI_LIVE_WRITE_ENABLE=1` + approval token)
- per-order max notional: $1.00 (100 cents)
- count cap: 1 contract per cycle
- explicit ticker allowlist:
  - KXWTAMATCH-26MAR20RAKKOS-RAK
  - KXWTAMATCH-26MAR20RAKKOS-KOS
- immediate flatten of acquired quantity
- stop on unfilled entry, non-flat post-state, or gate mismatch
