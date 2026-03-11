#!/usr/bin/env python3
"""Bootstrap monitor for Kalshi Market Agent.

Creates synthetic bootstrap artifacts for pipeline validation.
This script does not perform live market collection.
"""

from __future__ import annotations

import csv
from datetime import datetime, timedelta, timezone
from pathlib import Path


def _iso(ts: datetime) -> str:
    return ts.replace(microsecond=0).isoformat().replace("+00:00", "Z")


def main() -> int:
    repo_root = Path(__file__).resolve().parents[1]
    out_dir = repo_root / "artifacts" / "bootstrap"
    out_dir.mkdir(parents=True, exist_ok=True)

    price_path = out_dir / "price_history.bootstrap.csv"
    volume_path = out_dir / "volume_history.bootstrap.csv"

    base = datetime.now(timezone.utc).replace(second=0, microsecond=0)
    contracts = ["KXBT-2026-YES", "KXBT-2026-NO"]

    price_rows = []
    volume_rows = []

    for i in range(3):
        ts = _iso(base - timedelta(minutes=5 * (2 - i)))
        for c_idx, contract in enumerate(contracts):
            price = 48 + (i * 2) + c_idx
            volume = 100 + (i * 15) + (c_idx * 5)
            price_rows.append([
                ts,
                contract,
                f"{price:.2f}",
                "bootstrap_synthetic",
                "Synthetic bootstrap sample for monitoring pipeline validation",
            ])
            volume_rows.append([
                ts,
                contract,
                str(volume),
                "bootstrap_synthetic",
                "Synthetic bootstrap sample for monitoring pipeline validation",
            ])

    with price_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["timestamp_utc", "contract_id", "price_cents", "source", "note"])
        w.writerows(price_rows)

    with volume_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["timestamp_utc", "contract_id", "volume", "source", "note"])
        w.writerows(volume_rows)

    print(f"Wrote {len(price_rows)} synthetic price rows -> {price_path}")
    print(f"Wrote {len(volume_rows)} synthetic volume rows -> {volume_path}")
    print("Mode: bootstrap_synthetic (no live API requests)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
