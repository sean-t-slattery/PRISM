# Phase 14 Cron Failure Policy

1. **Fail-Closed**: any cron/task failure preserves PAPER_ONLY and blocks promotion.
2. **No Silent Retry Storms**: bounded retries only; escalate after threshold.
3. **State Integrity First**: failed jobs must not mutate canonical governance artifacts without atomic rewrite.
4. **Traceability**: all failure events require timestamped log reference and affected artifact list.
5. **Live-Trade Prohibition**: failure handling cannot bypass paper-only boundary.
