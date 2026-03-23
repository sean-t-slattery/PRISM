# PRISM_OVERHAUL_GAP_MATRIX

| gap | baseline | pass result |
|---|---|---|
| mandatory PRISM decision object | absent | implemented in `src/prism_director/trading/prism_decision.py` |
| execution requires decision artifact | absent | enforced in new path and connector |
| posterior controls side/price/size | absent | present in new PRISM-driven validation path |
| posterior-to-order audit trace | absent | present in `posterior_decision_trace.jsonl` artifacts |
| shadow proof of no-trade / side divergence | absent | passed in shadow mode |
| bounded demo validation | absent | architecture ready; execution blocked by missing auth in current environment |
