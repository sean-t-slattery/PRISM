# Resolved Breadth-Gap Memo (V3)

## Scope and source
- Registry analyzed: `/home/node/.openclaw/workspace/prism-backtesting/resolved_contract_settlement_registry.csv`
- Metadata join: `/home/node/.openclaw/workspace/kalshi-data/contracts.json`
- Current resolved-ingested set: `/home/node/.openclaw/workspace/prism-data/resolved_alpha_dataset.csv` (100 rows)
- Universe basis: finalized-only rows (`exclusion_reason IS NULL`)

## Headline
- **Resolved registry available:** 102,526
- **Currently ingested:** 100
- **Not yet ingested gap:** 102,426

## Gap quantification by required dimension

### 1) Category (explicit, registry-derivable)
| explicit_category | available | ingested | not_yet_ingested |
|---|---:|---:|---:|
| crosscategory_unknown | 90,900 | 100 | 90,800 |
| sports_mixed_combo | 11,621 | 0 | 11,621 |
| sports_basketball | 5 | 0 | 5 |

**Interpretation:** explicit non-basketball standalone category breadth is structurally limited in this resolved registry snapshot; most supply is bundled combo contracts.

### 2) Horizon profile
| horizon_bucket | available | ingested | not_yet_ingested |
|---|---:|---:|---:|
| intraday | 102,526 | 100 | 102,426 |

**Proof of constraint:** registry availability count for non-intraday horizon buckets is exactly **0**.

### 3) Liquidity profile (volume-proxy)
| liquidity_profile | available | ingested | not_yet_ingested |
|---|---:|---:|---:|
| zero | 85,281 | 83 | 85,198 |
| thin | 14,069 | 13 | 14,056 |
| moderate | 2,970 | 3 | 2,967 |
| deep | 206 | 1 | 205 |

### 4) Contract type
| contract_type | available | ingested | not_yet_ingested |
|---|---:|---:|---:|
| binary | 102,526 | 100 | 102,426 |

### 5) Regime proxy (available via event-family prefix)
| regime_proxy | available | ingested | not_yet_ingested |
|---|---:|---:|---:|
| crosscategory_combo | 90,900 | 100 | 90,800 |
| sports_multigame_extended | 11,621 | 0 | 11,621 |
| sports_nba_spread | 3 | 0 | 3 |
| sports_nba_single_game_combo | 2 | 0 | 2 |

## Additional non-basketball availability (proxy-inferred from contract title legs)
Even though explicit category labels are combo-dominant, proxy inference finds non-basketball legs inside resolved combo contracts:

| inferred_non_basketball_proxy | available | ingested | not_yet_ingested |
|---|---:|---:|---:|
| sports_tennis | 1,357 | 1 | 1,356 |
| sports_hockey | 1,255 | 0 | 1,255 |
| sports_soccer | 893 | 0 | 893 |
| sports_mma | 1 | 0 | 1 |

## Data unavailable vs not yet ingested (explicit separation)

### Not yet ingested
- Definition: rows present in resolved registry + metadata join, absent from `resolved_alpha_dataset.csv`.
- Count: **102,426**.

### Data unavailable / ambiguous
- No explicit standalone regime/category taxonomy beyond combo family prefixes in source registry/metadata.
- Proxy inference from titles leaves **45,028** rows `unclassified` and **7,119** `multi_sport_mixed` (ambiguous attribution), so these are breadth-ambiguous even though they are present.
- Horizon diversity unavailable in this registry snapshot: **0** rows outside intraday.

## Breadth conclusion
- A same-family basketball increase does **not** solve breadth.
- V3 should prioritize non-basketball proxy categories (tennis/hockey/soccer) from resolved-first pool, while explicitly documenting that:
  1) additions remain mostly combo-contract regime,
  2) additional horizon profile cannot be achieved from current resolved registry (exact count = 0 non-intraday).
