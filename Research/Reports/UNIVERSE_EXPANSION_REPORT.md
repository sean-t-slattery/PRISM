# Universe Expansion Report (Action 3)

## Objective
Build a **parallel** near-resolution candidate universe for Kalshi contracts likely to settle soon, **without replacing** the current primary universe.

- Primary universe remains unchanged: `kalshi-data/optimized_contract_universe.json` (30 markets)
- Parallel output: `kalshi-data/near_resolution_contract_universe.json`
- Replacement policy: **disabled** (`does_replace_primary_universe=false`)

## Data Scope (bounded lookups only)
Used only existing local market metadata, no broad rediscovery crawl:

- `kalshi-data/contracts.json` (snapshot metadata)
- `kalshi-data/optimized_contract_universe.json` (for exclusion of primary tickers)

## Candidate Selection Method
I applied a bounded, metadata-only screen to active contracts not already in the primary set.

### Heuristics encoded
1. **Time-to-expiration priority**
   - Preferred target: **24–72h to expiration**
   - Observed in snapshot: no active high-liquidity markets in that strict band
   - Fallback: nearest bounded horizon up to 360h (15d), still ranked by proximity to 72h

2. **High-volume filter**
   - Minimum `volume >= 100`

3. **Approaching resolution proxy**
   - Probability/price extreme via `yes_bid`, `yes_ask`, `last_price`
   - Markets near endpoints were prioritized (high near-resolution score)

4. **Recent liquidity spike proxy**
   - `volume_24h / max(volume,1)`
   - Spike-like concentration increased score

5. **Parallel-only isolation**
   - Any ticker in primary universe was excluded from expansion set

### Score components
Weighted composite score:
- 35% expiration proximity (targeting 72h)
- 30% volume strength
- 25% near-resolution price extremity
- 10% recent liquidity spike ratio

## Results Summary
From the bounded scan, selected **40 parallel candidates**.

Window counts from generated universe:
- Candidates within 72h: **0**
- Candidates within 7d: **0**
- Candidates within 15d: **40**

Reason for 72h/7d zeros: current snapshot’s nearest active liquid contracts cluster around ~250–310h to expiration, so strict 24–72h coverage is unavailable in this dataset slice.

## Expected Near-Term Resolution Counts
Using conservative settlement assumptions by window:
- 72h expected settlements: **0.0**
- 7d expected settlements: **0.0**
- 15d expected settlements: **32.0**

(Assumption used in artifact: ~80% of selected 15d candidates settle on/near schedule for linkage purposes.)

## Expected Settlement Coverage Uplift
Baseline primary universe size: **30 markets**
Parallel candidate universe size: **40 markets** (non-overlapping with primary)

Estimated uplift in potential settlement-linked coverage:
- **+40 additional candidate contracts** tracked in parallel
- Relative universe expansion capacity: **+133%** vs primary-only (40 / 30)
- Expected additional settled observations (15d horizon): **~32**

Interpretation: this expansion does not alter the primary pipeline; it adds a parallel lane expected to materially increase short-horizon settlement opportunities once the calendar reaches this snapshot’s nearest expirations.

## Operational Note
This is explicitly a **parallel experiment only**. No replacement or mutation of the primary universe was performed.