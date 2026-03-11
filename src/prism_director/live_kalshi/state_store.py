from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any, Dict, Optional


class PersistentStateStore:
    """Simple JSON persistence for workflow state checkpoints."""

    def __init__(self, state_path: str):
        self._path = Path(state_path)
        self._path.parent.mkdir(parents=True, exist_ok=True)
        if not self._path.exists():
            self._write({"version": 1, "updated_at": 0.0, "markets": {}, "meta": {}})

    def _read(self) -> Dict[str, Any]:
        try:
            return json.loads(self._path.read_text(encoding="utf-8"))
        except Exception:
            return {"version": 1, "updated_at": 0.0, "markets": {}, "meta": {"corrupt": True}}

    def _write(self, payload: Dict[str, Any]) -> None:
        payload["updated_at"] = float(time.time())
        self._path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    def upsert_market_state(self, market_id: str, state: Dict[str, Any]) -> None:
        payload = self._read()
        markets = payload.setdefault("markets", {})
        markets[str(market_id)] = dict(state)
        self._write(payload)

    def set_meta(self, key: str, value: Any) -> None:
        payload = self._read()
        meta = payload.setdefault("meta", {})
        meta[key] = value
        self._write(payload)

    def snapshot(self) -> Dict[str, Any]:
        data = self._read()
        data["state_path"] = str(self._path)
        return data
