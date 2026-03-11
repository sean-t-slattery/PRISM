# REMEDIATION_BLOCK_B_NEW_MARKET_INGESTION_REPORT

## Purpose
Concrete ingestion-expansion plan after Block B trigger activation.
Paper-only; read-only evidence basis.

## Expansion status
**Activated (research ingestion only).**
Placement whitelist remains unchanged.

## Candidate market families / contexts
Derived from Phase 7 required expansion set + observed discovery support patterns.

| Priority | Family / Context | Concrete context examples | Observed support in current discovery artifacts | Ingestion recommendation |
|---|---|---|---|---|
| P1 | `sports_sgp_crosscategory` | `KXMVECROSSCATEGORY-*` mixed-leg contracts (NBA + multi-sport legs) | Very high: 436–491 records/run among filtered Stage2 snapshots | Add immediately (research feed). This is the largest available throughput source. |
| P1 | `sports_nba_player_threes` | player prop legs with `: 3+` in title text | Moderate proxy support: 70–79 records/run mention `: 3+` | Add immediately via stat-leg parser in research ingestion. |
| P2 | `sports_nba_player_rebounds` | player rebound props | Not directly observable in current Stage2 normalized fields (0 explicit hits) | Add with guarded parser + observability counters; treat as exploratory until schema enrichment. |
| P2 | `sports_nba_player_blocks` | player blocks props | Not directly observable (0 explicit hits) | Same as above. |
| P2 | `sports_nba_player_steals` | player steals props | Not directly observable (0 explicit hits) | Same as above. |

## Cost model (concrete)
Assumes no paid API uplift; costs are implementation/ops only.

### One-time implementation effort
- Crosscategory ingestion parser + normalization hooks: **6–8 engineer-hours**
- Player-threes parser + QA: **4–6 engineer-hours**
- Rebounds/blocks/steals parser scaffolding + tests + telemetry: **10–14 engineer-hours**
- Reporting/monitoring updates (family-level support counters): **3–4 engineer-hours**

**Total one-time:** **23–32 engineer-hours**

### Ongoing per-week operating cost
- Artifact review + anomaly triage + schema drift checks: **2–3 engineer-hours/week**
- Compute/storage delta for larger ingestion snapshots: **<$10/week** at current run volume (JSON/CSV artifacts only)

## Expected support after expansion
- **Crosscategory:** high immediate support; likely dominates candidate flow.
- **Player threes:** moderate support; should increase non-core4 research opportunity count.
- **Rebounds/blocks/steals:** uncertain with current normalized field set; expected support depends on adding richer field capture in discovery (category/rules/structure fields).

## Upstream sufficiency constraints (must be tracked)
Current discovery pipeline shows:
- adaptive volume threshold degraded to `0.0`
- `category` missing in 100% of filtered records
- `volume` equals 0 in 100% of filtered records
- Stage3 aggregated live metrics files empty

Therefore, expansion should include **data-quality telemetry gates**, not just family list additions.

## Recommended ingestion rollout order
1. **Wave 1 (immediate):** crosscategory + threes
2. **Wave 2 (guarded):** rebounds + blocks + steals (only after field observability improves)
3. Add per-family minimum support counters before any future placement-whitelist discussion.

## Reproducible command trace
```bash
# Policy source for required expansion families and trigger logic
sed -n '1,220p' 'Phase 7/PHASE7_CAPITAL_REBASE_PLAN.md'
sed -n '1,220p' 'Phase 7/PHASE7_RECONCILIATION_MEMO.md'

# Discovery evidence (support context)
sed -n '1,220p' runs/STAGE2_20260306T032401Z/market_discovery/DISCOVERY_REPORT.md

python - <<'PY'
import json,glob,re,os
for p in sorted(glob.glob('runs/STAGE2_*/market_discovery/filtered_markets.json')):
    d=json.load(open(p))
    mkts=d['markets']
    txt=['%s %s'%((m.get('market_id') or ''),(m.get('title') or '')) for m in mkts]
    count_cc=sum(t.startswith('KXMVECROSSCATEGORY') for t in [m.get('market_id','') for m in mkts])
    count_threes=sum(bool(re.search(r': 3\+', t.lower())) for t in txt)
    count_reb=sum(bool(re.search(r'\brebound', t.lower())) for t in txt)
    count_blk=sum(bool(re.search(r'\bblock', t.lower())) for t in txt)
    count_stl=sum(bool(re.search(r'\bsteal', t.lower())) for t in txt)
    print(os.path.dirname(p), 'n=',len(mkts), 'crosscategory=',count_cc,
          'threes_proxy=',count_threes, 'rebounds=',count_reb,
          'blocks=',count_blk, 'steals=',count_stl)
PY
```

## Output references
- `Phase 7/PHASE7_CAPITAL_REBASE_PLAN.md`
- `Phase 7/PHASE7_RECONCILIATION_MEMO.md`
- `runs/STAGE2_20260306T032307Z/market_discovery/filtered_markets.json`
- `runs/STAGE2_20260306T032323Z/market_discovery/filtered_markets.json`
- `runs/STAGE2_20260306T032345Z/market_discovery/filtered_markets.json`
- `runs/STAGE2_20260306T032401Z/market_discovery/filtered_markets.json`
- `runs/STAGE3*/live_kalshi/metrics_aggregated.csv`

---
**Conclusion:** ingestion expansion is justified and should start with high-support crosscategory + threes, while rebound/block/steal ingestion is added under explicit observability gates.