# DEMO_OPERATOR_TRUTH_LAYER_AUDIT

Truth hierarchy used for demo write adjudication:
1. fills
2. positions
3. write acknowledgments
4. user_data_timestamp
5. get_order when available

Observed edge case:
- get_order may 404 even when a real fill occurred.
- system treats this as a surface inconsistency, not absence of venue action.
