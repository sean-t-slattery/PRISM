# PHASE5_TRADING_PLAYBOOK

Generated: 2026-03-10
Status: **Forward execution playbook under continuity hard block**

## 1) Operating Reality
- Current terminal gate state: **TERMINAL_NO_TRADE**
- Hard blocker: **C5 continuity incomplete** (`150 linked` vs `966 tested`, linkage basis 75%)
- Therefore this playbook defines:
  - what to do **now** (research mode),
  - what to do immediately **after** C5 is resolved (activation mode).

---

## 2) Candidate Buckets (from support-adjusted shortlist)

### A. Near-deployable candidates (execution-ready shape, not gate-approved)
- sports_nba_player_points
- sports_nba_spread
- sports_nba_total_points
- sports_nba_player_assists

### B. Research-worthy
- (none in current cut after strict unknown-profile override)

### C. Unusable but interesting
- sports_sgp_crosscategory (profile unknown; exploratory only)
- sports_nba_player_rebounds (thin/high-risk)

---

## 3) Pre-Activation Checklist (must pass before any live deployment)
1. **Continuity closure**: opt↔sim linkage coverage to 100%, orphan=0 for gate-facing set.
2. **Documentation closure**: fully populated Phase 5 trade placement artifact packet.
3. **Support integrity refresh**: recompute support profile after continuity closure.
4. **Risk sanity**: verify downside metrics on linked-only population (not raw sim universe).

If any of the above fails: remain in research mode.

---

## 4) Activation Protocol (once C5+C8 pass)
For each near-deployable candidate:
1. Start with minimal notional and strict exposure cap.
2. Use only fully linked strategy IDs present in canonical map.
3. Daily checks:
   - support drift,
   - concentration drift,
   - tail behavior (P10 deterioration),
   - mapping integrity.
4. Auto-downgrade to research if continuity fractures or support deteriorates.

---

## 5) Forward Research Queue
Priority order:
1. Harden NBA points/spread/totals/assists with additional resolved breadth.
2. De-risk rebounds family (improve support depth; reassess alpha risk).
3. Keep crosscategory SGP as hypothesis-only until horizon/liquidity profile is fully scoped and stable.

---

## 6) Governance Notes
- No raw-ROI-only ranking was used.
- All candidate statuses are continuity-aware and breadth-aware.
- Global gate override remains binding: **no live trade placement** while C5 hard fail persists.
