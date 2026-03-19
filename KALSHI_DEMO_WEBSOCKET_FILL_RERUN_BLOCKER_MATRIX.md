# KALSHI_DEMO_WEBSOCKET_FILL_RERUN_BLOCKER_MATRIX

| blocker_id | failure_condition | acceptable_evidence | pass_rule | fail_rule |
|---|---|---|---|---|
| PREFLIGHT | auth/secret/boundary regression | fresh auth pass + tracked-file private-key scan clear + explicit demo env | all preflight checks pass | any preflight fails |
| GATE | write executes without all controls | negative tests all blocked + default-off recheck | each missing condition blocks execution | any bypass |
| ENTRY_FILL | no coherent filled entry | buy submission + fill evidence across strongest available surfaces | buy_filled_count > 0 with coherent artifacts | buy unfilled/ambiguous |
| FLATTEN | no coherent flatten outcome | immediate sell submission + sell fill/flat post-state | sell evidence + flat or safely de-risked state | unresolved exposure or ambiguous flatten |
