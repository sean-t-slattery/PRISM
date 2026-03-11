# Phase 11 Runbook

## Execute

```bash
python3 scripts/run_phase11_autocorrection.py --run-id <RUN_ID>
```

Optional policy overrides:

```bash
python3 scripts/run_phase11_autocorrection.py \
  --run-id <RUN_ID> \
  --min-trades-support 5 \
  --min-hit-rate 0.50 \
  --severe-hit-rate 0.40 \
  --min-pnl-mean 0.0 \
  --severe-pnl-sum -0.10 \
  --min-health-score 0.0
```

## Verify artifacts

Expected output directory:
- `runs/<RUN_ID>/stage11/`

Required artifacts:
- `PHASE11_POLICY_CONFIG.json`
- `UNDERPERFORMANCE_DETECTION.json`
- `CORRECTION_ACTIONS.csv`
- `CORRECTED_STRATEGY_RANKING.csv`
- `RESEARCH_ROUTING_QUEUE.json`
- `CORRECTION_LOG.jsonl`
- `CORRECTION_MEMO.md`
- `DELEGATION_LEDGER.md`
- `CODE_AUDIT.md`
