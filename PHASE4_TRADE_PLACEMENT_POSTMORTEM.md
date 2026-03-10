# PHASE4_TRADE_PLACEMENT_POSTMORTEM

## 1. Executive Answer
TRADE_PLACEMENT was not approved because the evidence chain produced strong top-line candidate metrics but failed to establish approval-grade confidence at system level: support quality was weak across much of the candidate set (large LOW_SUPPORT exclusions and low survivor n), signal strength was highly concentrated in narrow conditions (not broadly generalizable), resolved/live data coverage remained narrow for deployment transfer, and the final gate artifact did not document a clear pass criterion mapping from upstream metrics to deployment authorization. Net: promising research signal, insufficient deployment confidence.

## 2. Exact Gate-Level Blockers
1. **Support-quality weakness after filtering** — **empirical + methodological**  
   - Leakage filter excluded 546/966 as LOW_SUPPORT; survivors 420.  
   - Backtesting/risk readout: 315/420 survivors had n<10; 399/420 had n<20.
2. **Signal concentration / lack of broad generalization** — **empirical**  
   - Positive signal outcomes concentrated in volume_min=0 pocket; performance collapses for stricter volume filters.
3. **Coverage/completeness mismatch in validation chain** — **methodological + operational**  
   - 200 realistic simulation strategy rows vs 150 optimization-grid strategy IDs leaves 50 simulated IDs without robustness-grid linkage.
4. **Data adequacy for deployment transfer not met** — **empirical + operational**  
   - Resolved/live datasets are clean for research, but narrow category/outcome coverage and shallow deployment-representative breadth reduced transfer confidence.
5. **Terminal gate rationale under-documented** — **governance**  
   - Final gate artifact states NOT_APPROVED but does not provide explicit criterion-level rejection reasons.

## 3. Why Strong Candidate Metrics Were Still Not Enough
The pipeline can show strong local winners and still correctly reject deployment when approval requires *global* evidence quality. Here, top candidates posted strong backtest and simulation rows, and robustness report shows many ROBUST cells, but those positives were not sufficient to clear approval because: (i) support distribution remained thin for most survivors, (ii) signal strength was regime-concentrated rather than broadly stable, (iii) a non-trivial portion of simulated IDs lacked optimization-linkage coverage, and (iv) deployment transfer confidence from current data scope was limited. Strong maxima do not override weak breadth and incomplete validation continuity.

## 4. Strategy Candidates That Came Closest
Closest families were the YES-side edge-threshold variants with volume_min=0 (e.g., STRAT_YES_t0.0_u0.2/0.3/0.4_v0 with max_positions 3/5/8), which led both backtest and realistic simulation rows. They fell short because approval requires evidence robustness beyond a concentrated pocket: support distribution concerns, generalization fragility under condition changes, and incomplete 200↔150 robustness linkage prevented approval-grade confidence.

## 5. Missing Evidence Required For Approval
1. Full candidate continuity: optimization robustness evidence for all simulated candidates intended for decision (not partial 150/200 mapping).  
2. Explicit significance/confidence layer in final decision pack (intervals/tests/power) for deployed candidate set, not only point-performance metrics.  
3. Clear minimum-support pass evidence for chosen deploy set under risk standard.  
4. Broader cross-condition signal validity showing stability beyond the narrow volume_min=0 regime.  
5. Terminal gate documentation that maps exact failed criteria to NOT_APPROVED decision.

## 6. Contradictions or Ambiguities in Current Artifact Set
1. **Pass-chain vs final no-go tension:** P4-M6/P4-M7/P4-M8 are marked PASSED, yet final decision is NOT_APPROVED without explicit criterion narrative.  
2. **Robustness count tension:** robustness report heavily ROBUST while interpretation note states “robustness mix and small resolved sample prevent approval.”  
3. **Performance vs deployability tension:** realistic simulator reports 200/200 positive, but decision remains no-go (suggesting evidence-standard mismatch, not pure performance failure).  
4. **Documentation ambiguity:** TRADE_PLACEMENT_GATE_DECISION.md contains verdict only, no explicit blockers.

## 7. Final Director Judgment
**Justified but poorly documented.**  
The no-go appears substantively defensible given support weakness, concentration risk, transferability limits, and validation continuity gaps. However, the final gate artifact is under-specified and does not explicitly enumerate failed approval criteria, creating avoidable ambiguity between strong upstream metrics and final denial.
