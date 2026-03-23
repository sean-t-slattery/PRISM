# PRISM_OVERHAUL_GAP_MATRIX

| gap | baseline | pass result |
|---|---|---|
| mandatory PRISM decision object | absent | implemented in `src/prism_director/trading/prism_decision.py` |
| execution requires decision artifact | absent | partial: new validation path enforces it; legacy heuristic paths still exist |
| posterior controls side/price/size | absent | present in new PRISM-driven validation path |
| posterior-to-order audit trace | absent | present in `posterior_decision_trace.jsonl` artifacts |
| shadow proof of no-trade / side divergence | absent | passed in shadow mode |
| bounded demo validation | absent | blocked by missing auth in this environment |
