# KALSHI_DEMO_CORRECTED_RERUN_WORKFLOW_REVALIDATION_NOTE

## Coherence checks
- corrected trade-cycle harness executed under explicit gate controls
- read-only smoke rerun after cycle still passed
  - artifact: `runs/kalshi-demo-readonly-20260319T2127Z/kalshi_demo_read_only/read_only_smoke.json`
- default-off gate state rechecked
  - artifact: `runs/kalshi-demo-writegate-20260319T2127Z/kalshi_demo_write_gate/write_gate_result.json`

## Coherence judgement
Workflow remains coherent and bounded, but this rerun did not produce a filled entry position, so full buy->sell lifecycle coherence cannot be claimed.
