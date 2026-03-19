# KALSHI_DEMO_BOUNDARY_NOTE

- This pass is a targeted lifecycle investigation for Kalshi DEMO write-path behavior.
- It is not production integration.
- It is not unrestricted live or demo trading permission.
- No uncontrolled venue-side write actions were executed in this investigation pass.
- Official contract reconciliation showed cancel semantics require `DELETE /portfolio/orders/{order_id}`.
- Query/read surfaces may lag immediate exchange-side state; do not overclaim lifecycle coherence from one surface alone.
