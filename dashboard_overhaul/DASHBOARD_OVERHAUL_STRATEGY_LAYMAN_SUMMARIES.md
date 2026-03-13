# Dashboard Overhaul Strategy Layman Summaries

## What is deployable right now?
Only a tightly restricted NBA core set is deployable, and only under monitored-go safeguards:
- `sports_nba_player_points`
- `sports_nba_spread`
- `sports_nba_total_points`
- `sports_nba_player_assists`

This is **not open deployment**. It is bounded by C2/C5/C7 restrictions and linked-chain requirements.

## Plain-English status dictionary
- **Operable now**: Strategy is whitelisted and eligible for monitored restricted-go placement.
- **Research-only**: Strategy may look interesting analytically but is not approved for deployment.
- **Unknown retired/quarantined**: Canonical Phase 6 registry does not explicitly encode those flags; dashboard must show this as unknown, not false.

## Family-level summaries
### 1) sports_nba_player_points
- **Status**: Deployable (restricted monitored-go)
- **Why**: Included in whitelist core4 and linked to approved OPT/SIM chain.
- **Practical meaning**: Can be used, but only inside the pretrade/monitoring control envelope.

### 2) sports_nba_spread
- **Status**: Deployable (restricted monitored-go)
- **Why**: Same whitelist and linked-chain posture as above.
- **Practical meaning**: Eligible for controlled placement only.

### 3) sports_nba_total_points
- **Status**: Deployable (restricted monitored-go)
- **Why**: In canonical whitelist set with approved linkage.
- **Practical meaning**: Allowed within strict guardrail controls.

### 4) sports_nba_player_assists
- **Status**: Deployable (restricted monitored-go)
- **Why**: Included in allowed market contexts for all phase6 deployable rows.
- **Practical meaning**: Production-usable only in bounded mode.

### 5) sports_sgp_crosscategory
- **Status**: Research-only
- **Why**: Canonical ranking marks `RESEARCH_ONLY_NOT_DEPLOYABLE`.
- **Practical meaning**: Keep for exploration; no deployment claim.

### 6) sports_nba_player_rebounds
- **Status**: Research-only
- **Why**: Not whitelisted, explicitly outside deployable shortlist posture.
- **Practical meaning**: Hold in backlog/research lane.

## UX copy suggestion for uncertainty
When retired/quarantined flags are absent:
> "Retired/quarantined status is not explicitly provided in current canonical registry; shown as unknown pending governance metadata extension."
