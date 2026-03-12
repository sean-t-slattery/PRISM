# PHASE16_GOVERNANCE_SPEC.md

## Phase 16 — Signal/Strategy Redevelopment and Market Expansion

### Objective
Improve the empirical candidate set (not merely document weakness) under $300 constraints.

### Mandatory mindset
If a current approach is weak:
- improve it here,
- or try it elsewhere,
- or try something materially new.

### Mandatory requirements
1. Audit signal families for:
   - information content
   - replay dependence
   - forward stability
   - YES/NO asymmetry
   - market concentration
   - fee/slippage sensitivity
   - transfer behavior
2. Audit strategy families for:
   - $300 viability
   - friction resilience
   - context dependence
   - failure-mode clustering
3. Classify each family into:
   - PROMOTE
   - REVISE
   - QUARANTINE
   - RETIRE
4. Build improved/alternative signal families.
5. Build improved/alternative strategy families.
6. Search better contexts:
   - aligned markets
   - non-aligned markets
   - lower-priced contracts
   - cleaner observability
   - better small-cap fit
   - new event structures
7. Maintain trade-data-first / orderbook-second architecture.
8. Add small-cap feasibility scoring for every candidate.
9. Add failure-mode attribution:
   - why wins
   - why loses
   - where losses cluster
   - directional vs sample-driven vs liquidity-driven edge
10. Formalize research queue routes:
   - FIX_HERE
   - TRY_ELSEWHERE
   - TRY_SOMETHING_NEW

### Required deliverables
- PHASE16_SIGNAL_AUDIT.md
- PHASE16_STRATEGY_AUDIT.md
- PHASE16_PROMOTE_REVISE_QUARANTINE_RETIRE.csv
- PHASE16_NEW_SIGNAL_LIBRARY.md
- PHASE16_NEW_STRATEGY_LIBRARY.md
- PHASE16_MARKET_EXPANSION_REPORT.md
- PHASE16_OLD_VS_NEW_COMPARISON.csv
- PHASE16_CANDIDATE_SET_FOR_RERUN.csv
- PHASE16_SMALL_CAPITAL_FEASIBILITY_SCORING.csv
- PHASE16_FAILURE_MODE_ATTRIBUTION_REPORT.md
- PHASE16_RESEARCH_QUEUE_RULES.md
- PHASE16_CODE_AUDIT.md
- PHASE16_DELEGATION_LEDGER.md

### Minimum success criteria
- materially distinct strategies (not cosmetic)
- all active strategies repo-native and documented
- all rerun candidates have small-cap scoring
- all rerun candidates have failure-mode attribution
- evidence-based market expansion
- usable research queue formalization

### Hard constraints
- paper-only; no live trades
- director must delegate substantive implementation across verticals
