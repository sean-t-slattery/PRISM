# Phase 15 Time Split Specification

- sort_key: `close_time`
- monotone_after_sort: `True`
- train_rows: `27`
- validation_rows: `9`
- test_rows: `9`
- policy: deterministic chronological split with no overlap and no fallback source substitution.
