# DEMO_OPERATOR_TRUTH_LAYER_AUDIT

Truth surfaces used in demo write cycles:
- write acknowledgments
- fills endpoint
- positions endpoint
- user_data_timestamp
- local cycle artifacts

Observed caveat:
- `GET /portfolio/orders/{order_id}` intermittently returns 404 for otherwise evidenced fills.
- Fills + positions remained coherent for state adjudication and final flatness.
