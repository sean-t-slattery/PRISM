from __future__ import annotations

import csv
import json
import os
from collections import Counter
from typing import Any, Dict, List

from src.prism_director.stage8.control_plane import (
    ControlPlaneConfig,
    PretradeValidator,
    TriggerEngine,
    default_trigger_table,
    utc_now_iso,
)


def _rows() -> List[Dict[str, Any]]:
    base_meta = {
        "strategy_id": "s7-threshold-v1",
        "signal_version": "2026.03.11",
        "checksum": "abc12345deadbeef",
        "event_ts": "2026-03-11T06:00:00Z",
    }
    valid = {
        "order_id": "ord-1001",
        "account_id": "acct-a",
        "market_id": "KXBTC-2026-03-15-ABOVE-90K",
        "side": "YES",
        "price": 0.58,
        "qty": 40,
        "nonce": "n-1001",
        "metadata": base_meta,
    }
    return [
        valid,
        {**valid, "order_id": "ord-1002", "nonce": "n-1002", "market_id": "NOT-WHITELISTED"},
        {**valid, "order_id": "ord-1003", "nonce": "n-1003", "price": 1.2},
        {**valid, "order_id": "ord-1004", "nonce": "n-1004", "qty": 0},
        {**valid, "order_id": "ord-1005", "nonce": "n-1005", "qty": 500, "price": 0.9},
        {**valid, "order_id": "ord-1006", "nonce": "n-1006", "metadata": {"strategy_id": "bad"}},
        {**valid, "order_id": "ord-1001", "nonce": "n-1007"},  # duplicate order id
        {**valid, "order_id": "ord-1008", "nonce": "n-1001"},  # duplicate nonce
    ]


def main() -> int:
    out_dir = os.path.join("Phase 8")
    data_dir = os.path.join(out_dir, "Data Tables")
    os.makedirs(data_dir, exist_ok=True)

    cfg = ControlPlaneConfig(
        market_whitelist={"KXBTC-2026-03-15-ABOVE-90K", "KXETH-2026-03-15-ABOVE-6K"},
        account_capital={"acct-a": 1000.0, "acct-b": 250.0},
        min_price=0.01,
        max_price=0.99,
        min_qty=1,
        max_qty=1000,
        max_notional_per_order=300.0,
    )

    rows = _rows()
    validator = PretradeValidator(cfg=cfg)
    results = validator.validate_rows(rows)
    triggers = TriggerEngine().apply(results)

    # Write trigger table
    trigger_table = default_trigger_table()
    trigger_table_path = os.path.join(data_dir, "TRIGGER_TABLE.csv")
    with open(trigger_table_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["reason_code", "action", "severity"])
        w.writeheader()
        for r in trigger_table:
            w.writerow(r)

    # Write dryrun row-level report
    dryrun_path = os.path.join(data_dir, "DRYRUN_VALIDATION_ROWS.csv")
    with open(dryrun_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(
            f,
            fieldnames=[
                "row_index",
                "order_id",
                "is_valid",
                "reason_code",
                "reason_detail",
                "notional",
                "trigger_action",
                "trigger_severity",
            ],
        )
        w.writeheader()
        for vr, td in zip(results, triggers):
            w.writerow(
                {
                    "row_index": vr.row_index,
                    "order_id": vr.order_id,
                    "is_valid": vr.is_valid,
                    "reason_code": vr.reason_code,
                    "reason_detail": vr.reason_detail,
                    "notional": f"{vr.notional:.4f}",
                    "trigger_action": td.action,
                    "trigger_severity": td.severity,
                }
            )

    # Validation report
    counts = Counter(r.reason_code for r in results)
    valid_n = sum(1 for r in results if r.is_valid)
    invalid_n = len(results) - valid_n

    report_path = os.path.join(out_dir, "PHASE8_VALIDATION_REPORT.md")
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("# Phase 8 Validation Report\n\n")
        f.write(f"- generated_at: {utc_now_iso()}\n")
        f.write(f"- rows_total: {len(results)}\n")
        f.write(f"- rows_valid: {valid_n}\n")
        f.write(f"- rows_invalid: {invalid_n}\n\n")
        f.write("## Reason-code distribution\n\n")
        for code, n in sorted(counts.items()):
            f.write(f"- {code}: {n}\n")
        f.write("\n## Output artifacts\n\n")
        f.write(f"- `{trigger_table_path}`\n")
        f.write(f"- `{dryrun_path}`\n")

    print(json.dumps({
        "rows_total": len(results),
        "rows_valid": valid_n,
        "rows_invalid": invalid_n,
        "reason_counts": dict(counts),
        "report_path": report_path,
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
