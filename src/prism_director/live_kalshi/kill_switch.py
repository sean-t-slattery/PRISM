from __future__ import annotations

import json
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Optional


@dataclass
class KillSwitchState:
    enabled: bool
    reason: Optional[str]
    updated_at: float


class GlobalKillSwitchService:
    """File-backed global kill-switch for live workflow safety.

    State file format:
    {
      "enabled": false,
      "reason": null,
      "updated_at": 0
    }
    """

    def __init__(self, state_path: str):
        self._path = Path(state_path)
        self._path.parent.mkdir(parents=True, exist_ok=True)
        if not self._path.exists():
            self.set_enabled(False, reason="initialized")

    def load(self) -> KillSwitchState:
        try:
            raw = json.loads(self._path.read_text(encoding="utf-8"))
            return KillSwitchState(
                enabled=bool(raw.get("enabled", False)),
                reason=raw.get("reason"),
                updated_at=float(raw.get("updated_at", 0.0)),
            )
        except Exception:
            return KillSwitchState(enabled=True, reason="state_parse_error", updated_at=time.time())

    def set_enabled(self, enabled: bool, *, reason: Optional[str] = None) -> KillSwitchState:
        st = {
            "enabled": bool(enabled),
            "reason": reason,
            "updated_at": float(time.time()),
        }
        self._path.write_text(json.dumps(st, indent=2) + "\n", encoding="utf-8")
        return KillSwitchState(**st)

    def is_tripped(self) -> bool:
        return self.load().enabled

    def snapshot(self) -> Dict[str, Any]:
        st = self.load()
        return {"enabled": st.enabled, "reason": st.reason, "updated_at": st.updated_at, "state_path": str(self._path)}
