# RESTRICTED_LIVE_KILL_SWITCH_AND_STOP_RULES

Kill-switch conditions:
- live gate disabled or token mismatch
- any non-zero unresolved post-cycle position
- write endpoint errors with ambiguous position state
- inability to verify fills/positions

Stop rules:
- max one contract per cycle
- no retries if lifecycle coherence degrades
- terminate pilot on first unresolved exposure
