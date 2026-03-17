from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List


@dataclass
class PathCheck:
    path: str
    exists: bool
    age_seconds: float | None
    non_empty: bool
    status: str


def _age_seconds(p: Path, now_ts: float) -> float | None:
    try:
        return max(0.0, now_ts - p.stat().st_mtime)
    except FileNotFoundError:
        return None


def run_health_precheck(
    repo_root: str | Path,
    required_paths: List[str],
    freshness_sla_seconds: float = 60.0 * 60.0 * 24.0,
) -> Dict[str, object]:
    root = Path(repo_root)
    now = datetime.now(timezone.utc)
    now_ts = now.timestamp()

    checks: List[Dict[str, object]] = []
    missing = 0
    stale = 0
    for rel in required_paths:
        p = (root / rel).resolve()
        exists = p.exists()
        age = _age_seconds(p, now_ts)
        non_empty = exists and p.is_file() and p.stat().st_size > 0

        if not exists:
            status = "missing"
            missing += 1
        elif age is not None and age > freshness_sla_seconds:
            status = "stale"
            stale += 1
        elif exists and p.is_file() and not non_empty:
            status = "empty"
        else:
            status = "ok"

        checks.append(
            {
                "path": rel,
                "exists": exists,
                "age_seconds": age,
                "non_empty": non_empty,
                "status": status,
            }
        )

    overall_ok = (missing == 0) and (stale == 0)
    return {
        "checked_at_utc": now.isoformat(),
        "freshness_sla_seconds": freshness_sla_seconds,
        "overall_ok": overall_ok,
        "missing_count": missing,
        "stale_count": stale,
        "checks": checks,
    }
