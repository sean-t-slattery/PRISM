from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def stable_checksum(payload: Dict[str, Any]) -> str:
    blob = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(blob).hexdigest()


def write_structured_log(log_path: str | Path, record: Dict[str, Any]) -> Dict[str, Any]:
    out_path = Path(log_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    normalized = dict(record)
    normalized.setdefault("ts_utc", utc_now_iso())
    normalized["checksum_marker"] = stable_checksum(normalized)

    with out_path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(normalized, sort_keys=True) + "\n")

    return normalized
