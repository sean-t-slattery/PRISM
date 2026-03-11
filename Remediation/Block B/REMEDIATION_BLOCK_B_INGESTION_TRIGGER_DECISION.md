# REMEDIATION_BLOCK_B_INGESTION_TRIGGER_DECISION

## Decision
**TRIGGERED** — activate Block B ingestion expansion branch (research-ingestion only, no placement scope change).

## Why this is triggered
Phase 7 defines Trigger T1 as:
- **qualified opportunities <12 over trailing 7 days in core4**
- then activate ingestion expansion for rebounds / sgp_crosscategory / threes / blocks / steals.

Given current upstream data shape, core4 opportunity accounting is not sufficiently observable/reliable; this itself is an upstream sufficiency failure and is treated as trigger-breaching under fail-safe policy.

## Evidence snapshot (paper-only; read-only discovery artifacts)
1. **$300 viability remains conditionally feasible but fragile** (Phase 7 policy):
   - `Phase 7/PHASE7_FEASIBILITY_REPORT.md`
   - `Phase 7/PHASE7_CAPITAL_REBASE_PLAN.md`
   - `Phase 7/PHASE7_REBASE_DECISION.md`

2. **Discovery output quality indicates upstream insufficiency for core4 throughput accounting**:
   - In all sampled Stage2 discovery runs, `used_volume_threshold` fell to `0.0`.
   - 100% of filtered records had `category=null`.
   - 100% of filtered records had `volume=0`.
   - Selected top-10 are all `KXMVECROSSCATEGORY-*` mixed contracts, not explicit core4 family labels.

3. **Stage3 live ingestion smoke produced no aggregated metric rows**:
   - `runs/STAGE3*/live_kalshi/metrics_aggregated.csv` all empty (`rows=0`), so no empirical support for stable qualified-opportunity cadence.

## Trigger judgement
Because the prerequisite observable support signal for core4 opportunities is absent (not just low), the system cannot demonstrate satisfaction of T1’s >=12 threshold. Under conservative governance, this is equivalent to **T1 breach** for contingency activation.

## Scope of activation
- **Activate ingestion expansion in research mode only**.
- Keep placement governance unchanged (still core4 whitelist only) pending separate whitelist process.

## Reproducible command trace
```bash
# 1) Confirm trigger policy text and viability framing
sed -n '1,220p' 'Phase 7/PHASE7_CAPITAL_REBASE_PLAN.md'
sed -n '1,220p' 'Phase 7/PHASE7_FEASIBILITY_REPORT.md'
sed -n '1,220p' 'Phase 7/PHASE7_REBASE_DECISION.md'

# 2) Inspect discovery run artifacts (example latest)
sed -n '1,220p' runs/STAGE2_20260306T032401Z/market_discovery/DISCOVERY_REPORT.md
sed -n '1,220p' runs/STAGE2_20260306T032401Z/market_discovery/selected_markets.json

# 3) Quantify upstream sufficiency across Stage2 runs
python - <<'PY'
import json,glob,collections,os
for p in sorted(glob.glob('runs/STAGE2_*/market_discovery/filtered_markets.json')):
    d=json.load(open(p))
    c=collections.Counter()
    nullcat=0
    zero_vol=0
    for m in d['markets']:
        mid=m.get('market_id') or ''
        if mid.startswith('KXMVECROSSCATEGORY'): c['KXMVECROSSCATEGORY']+=1
        elif mid.startswith('KXMVESPORTSMULTIGAMEEXTENDED'): c['KXMVESPORTSMULTIGAMEEXTENDED']+=1
        elif mid.startswith('KXMVE'): c['KXMVE_OTHER']+=1
        else: c['OTHER']+=1
        if m.get('category') in (None,''): nullcat+=1
        if float(m.get('volume',0) or 0)==0: zero_vol+=1
    print(os.path.dirname(p), 'n',len(d['markets']),'thr',d.get('used_volume_threshold'),
          'null_category',f"{nullcat}/{len(d['markets'])}",
          'zero_volume',f"{zero_vol}/{len(d['markets'])}",
          'prefix_counts',dict(c))
PY

# 4) Check Stage3 aggregation sufficiency
python - <<'PY'
import pandas as pd,glob
for p in glob.glob('runs/STAGE3*/live_kalshi/metrics_aggregated.csv'):
    df=pd.read_csv(p)
    print(p, 'rows', len(df))
PY
```

## Referenced outputs
- `runs/STAGE2_20260306T032307Z/market_discovery/*`
- `runs/STAGE2_20260306T032323Z/market_discovery/*`
- `runs/STAGE2_20260306T032345Z/market_discovery/*`
- `runs/STAGE2_20260306T032401Z/market_discovery/*`
- `runs/STAGE3_20260306T034947Z/live_kalshi/metrics_aggregated.csv`
- `runs/STAGE3B_20260306T053441Z/live_kalshi/metrics_aggregated.csv`
- `runs/STAGE3C_20260306T054554Z/live_kalshi/metrics_aggregated.csv`

---
**Final:** Block B ingestion expansion trigger is **ON**.