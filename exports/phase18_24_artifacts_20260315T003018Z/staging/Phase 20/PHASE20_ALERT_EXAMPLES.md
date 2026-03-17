# PHASE20_ALERT_EXAMPLES

Generated from fixture-based reliability demo.

No live trading actions are executed.

## WARN fixture
- global_severity: `WARN`
- global_action: `DEGRADE`
- allow_strategy_output: `True`
- degraded_mode: `True`
- reasons:
  - none

## ALERT fixture
- global_severity: `ALERT`
- global_action: `ALERT`
- allow_strategy_output: `True`
- degraded_mode: `True`
- reasons:
  - M001:value=220.0 vs warn>60.0/alert>180.0/safe_stop>600.0
  - M002:value=0.14 vs warn>0.05/alert>0.1/safe_stop>0.25
  - M005:value=120.0 vs warn>25.0/alert>100.0/safe_stop>250.0
  - M007:value=0.12 vs warn>0.05/alert>0.1/safe_stop>0.2
  - M009:value=350.0 vs warn>120.0/alert>300.0/safe_stop>900.0

## SAFE_STOP fixture
- global_severity: `SAFE_STOP`
- global_action: `SAFE_STOP`
- allow_strategy_output: `False`
- degraded_mode: `True`
- reasons:
  - M001:value=920.0 vs warn>60.0/alert>180.0/safe_stop>600.0
  - M002:value=0.3 vs warn>0.05/alert>0.1/safe_stop>0.25
  - M003:value=3.0 vs warn>0.0/alert>1.0/safe_stop>2.0
  - M004:value=2.0 vs warn>0.0/alert>1.0/safe_stop>2.0
  - M005:value=300.0 vs warn>25.0/alert>100.0/safe_stop>250.0
  - M006:value=2.0 vs warn>0.0/alert>1.0/safe_stop>2.0
  - M007:value=0.25 vs warn>0.05/alert>0.1/safe_stop>0.2
  - M008:value=3.0 vs warn>0.0/alert>1.0/safe_stop>2.0
  - M009:value=1200.0 vs warn>120.0/alert>300.0/safe_stop>900.0
