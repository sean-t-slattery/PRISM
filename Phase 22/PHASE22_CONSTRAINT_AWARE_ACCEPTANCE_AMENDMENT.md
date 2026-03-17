# PHASE22 Constraint-Aware Acceptance Amendment

## Why wall-clock 24/7 evidence is unavailable
- Current environment does not provide a controlled, continuously running 24/7 wall-clock execution lane with immutable uptime telemetry for 28+ days.
- Existing Phase22 artifacts before this amendment were fixture-level and short-window evidence, not continuous runtime evidence.
- Therefore, Phase22 acceptance must be scoped to **historical emulation-equivalent evidence**, not physical wall-clock continuity claims.

## Amended acceptance standard (rigorous, conservative)
1. Horizon equivalent to at least 28 days at 5-minute cadence (simulated timestamps permitted).
2. Every tick must emit heartbeat, monitor snapshot, and state snapshot records.
3. At least one restart/resume drill with continuity checks must be recorded.
4. Dashboard freshness must be measurable per tick, with stale events explicitly logged.
5. All anomalies must be enumerated and retained (no silent suppression).
6. Claims must remain conservative: **emulation-equivalent only; no 24/7 wall-clock uptime claim**.

## 5-minute heartbeat semantics on resolved markets
- Heartbeat cadence: fixed 5-minute emulated interval.
- Dataset context: resolved historical markets (`data/remediation/block_b/remediated_resolved_dataset.csv`).
- Each heartbeat includes run_id, tick_index, desk_state, and resolved-market emulation classification.
- Gaps are not interpreted as wall-clock outages; instead, continuity is assessed over emulated tick sequence.

Amendment applied on 2026-03-16T01:20:20.681274Z for run `phase22-emulation-20260316T0118Z`.
