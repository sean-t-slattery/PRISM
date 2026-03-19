# KALSHI_DEMO_CORRECTED_RERUN_BLOCKER_MATRIX

| blocker_id | failure_condition | acceptable evidence | unacceptable substitute | pass_rule | fail_rule |
|---|---|---|---|---|---|
| PREFLIGHT_SAFETY | auth fails, tracked secret appears, or env ambiguity | fresh auth pass + tracked-file secret scan clear + explicit demo env checks | prior-pass claims only | all preflight checks pass in this rerun window | any preflight check fails |
| GATE_BYPASS | write executes with missing controls | negative-path gate tests all blocked + code audit | one positive gate run only | each missing gate condition blocks execution | any bypass found |
| ENTRY_FILL_UNPROVEN | entry submitted but no coherent fill/position evidence | buy response + fill/position surfaces + local capture coherence | accepted submission alone | fill/position confirmed coherently | fill/position remains unconfirmed |
| FLATTEN_UNPROVEN | no confirmed sell-to-flat after entry fill | sell submission+lifecycle evidence and final flat/de-risked state | intent-to-sell only | flat/de-risked state evidenced | final state ambiguous exposure |
