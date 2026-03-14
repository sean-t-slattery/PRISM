from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List


DEFAULT_STATE_PATH = "runs/phase18_automation_state.json"
DEFAULT_MANIFEST_PATH = "PAPER_RUN_MANIFEST.json"


def _read_json(path: Path, default: Dict[str, Any]) -> Dict[str, Any]:
    if not path.exists():
        return dict(default)
    try:
        with path.open("r", encoding="utf-8") as f:
            loaded = json.load(f)
            return loaded if isinstance(loaded, dict) else dict(default)
    except Exception:
        return dict(default)


def _write_json(path: Path, payload: Dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, sort_keys=True)


def update_manifests_state(
    *,
    repo_root: str | Path,
    run_id: str,
    trigger_source: str,
    commit_sha: str,
    status: str,
    failure_reason: str,
    artifacts: List[str],
    freshness_summary: Dict[str, Any],
    state_path: str = DEFAULT_STATE_PATH,
    manifest_path: str = DEFAULT_MANIFEST_PATH,
) -> Dict[str, str]:
    root = Path(repo_root)
    now = datetime.now(timezone.utc).isoformat()

    state_abspath = root / state_path
    manifest_abspath = root / manifest_path

    state = _read_json(state_abspath, default={"history": []})
    history = state.get("history") if isinstance(state.get("history"), list) else []
    record = {
        "run_id": run_id,
        "ts_utc": now,
        "trigger_source": trigger_source,
        "commit_sha": commit_sha,
        "status": status,
        "failure_reason": failure_reason,
        "artifacts": artifacts,
        "freshness_summary": freshness_summary,
    }
    history.append(record)
    state["history"] = history[-200:]
    state["last_run"] = record
    _write_json(state_abspath, state)

    manifest = _read_json(manifest_abspath, default={"paper_runs": []})
    paper_runs = manifest.get("paper_runs") if isinstance(manifest.get("paper_runs"), list) else []
    paper_runs.insert(
        0,
        {
            "timestamp": now,
            "run_id": run_id,
            "phase": "phase18_automation_cycle",
            "trigger_source": trigger_source,
            "status": status,
            "failure_reason": failure_reason,
            "commit_sha": commit_sha,
            "artifact_count": len(artifacts),
        },
    )
    manifest["paper_runs"] = paper_runs[:500]
    manifest["updated_at"] = now
    _write_json(manifest_abspath, manifest)

    return {
        "state_path": str(state_path),
        "manifest_path": str(manifest_path),
    }
