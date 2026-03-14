from __future__ import annotations

import json
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List


class StateStore:
    """Canonical file-backed persistence for Phase 19 desk state."""

    def __init__(self, root_dir: str | Path = "runs/phase19_state") -> None:
        self.root_dir = Path(root_dir)
        self.root_dir.mkdir(parents=True, exist_ok=True)

    def path(self, name: str) -> Path:
        p = self.root_dir / name
        p.parent.mkdir(parents=True, exist_ok=True)
        return p

    @staticmethod
    def now_iso() -> str:
        return datetime.now(timezone.utc).isoformat()

    def atomic_write_json(self, relpath: str, payload: Dict[str, Any]) -> Path:
        target = self.path(relpath)
        fd, tmp_name = tempfile.mkstemp(prefix=f".{target.name}.", suffix=".tmp", dir=str(target.parent))
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as tmp:
                json.dump(payload, tmp, indent=2, sort_keys=True)
                tmp.write("\n")
                tmp.flush()
                os.fsync(tmp.fileno())
            os.replace(tmp_name, target)
        finally:
            if os.path.exists(tmp_name):
                os.unlink(tmp_name)
        return target

    def read_json(self, relpath: str, default: Dict[str, Any] | None = None) -> Dict[str, Any]:
        p = self.path(relpath)
        if not p.exists():
            return {} if default is None else default
        with p.open("r", encoding="utf-8") as f:
            return json.load(f)

    def append_jsonl(self, relpath: str, record: Dict[str, Any]) -> Path:
        p = self.path(relpath)
        line = json.dumps(record, sort_keys=True)
        with p.open("a", encoding="utf-8") as f:
            f.write(line + "\n")
            f.flush()
            os.fsync(f.fileno())
        return p

    def read_jsonl(self, relpath: str) -> List[Dict[str, Any]]:
        p = self.path(relpath)
        if not p.exists():
            return []
        out: List[Dict[str, Any]] = []
        with p.open("r", encoding="utf-8") as f:
            for line in f:
                s = line.strip()
                if not s:
                    continue
                out.append(json.loads(s))
        return out
