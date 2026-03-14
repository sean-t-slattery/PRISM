# Phase 18 Daily Run Summary (Sample)

- run_id: `phase18-20260314T154800Z`
- trigger_source: `cron`
- started_at_utc: `2026-03-14T15:48:00.120000+00:00`
- ended_at_utc: `2026-03-14T15:48:01.012000+00:00`
- commit_sha: `9f2c1f2d30ab8f9b76f0de2a6d1d5a0405f0321e`
- status: `success`
- failure_reason: ``
- checksum_marker: `7f8f3ef7e0f65ea3b3bc8d346e1f8c80e32644cd940c6f3c24e8df84a5e664f2`

## Freshness Summary

```json
{
  "checked_at_utc": "2026-03-14T15:48:00.415000+00:00",
  "checks": [
    {
      "age_seconds": 1800.2,
      "exists": true,
      "non_empty": true,
      "path": "PAPER_RUN_MANIFEST.json",
      "status": "ok"
    },
    {
      "age_seconds": 220.8,
      "exists": true,
      "non_empty": true,
      "path": "results/paper_artifacts/claim_table.md",
      "status": "ok"
    }
  ],
  "freshness_sla_seconds": 86400.0,
  "missing_count": 0,
  "overall_ok": true,
  "stale_count": 0
}
```

## Output Artifacts

- `runs/phase18_logs/phase18_cycle.jsonl`
- `runs/phase18_automation_state.json`
- `PAPER_RUN_MANIFEST.json`
- `Phase 18/daily_runs/phase18-20260314T154800Z/DAILY_RUN_SUMMARY.md`
