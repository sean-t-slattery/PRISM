from __future__ import annotations

import argparse
import json
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def run(repo_root: Path, lane_id: str, interval_s: int, cycles: int, resume: bool = False) -> Dict[str, Any]:
    lane_root = repo_root / "runs" / "phase22_wall_clock" / lane_id
    lane_root.mkdir(parents=True, exist_ok=True)
    state_path = lane_root / "controller_state.json"

    if resume and state_path.exists():
        state = json.loads(state_path.read_text(encoding="utf-8"))
        tick_start = int(state.get("completed_cycles", 0))
        events: List[Dict[str, Any]] = list(state.get("events", []))
    else:
        tick_start = 0
        events = []

    # rotating lane: warn -> alert -> safestop -> failclosed
    lane_types = [
        ("warn", "runs/phase18/test_inputs/warn_anchor.txt"),
        ("alert", "runs/phase18/test_inputs/alert_anchor.txt"),
        ("safestop", "runs/phase18/test_inputs/safe_anchor.txt"),
        ("failclosed", "runs/phase18/test_inputs/does_not_exist.txt"),
    ]

    for i in range(tick_start, cycles):
        lane, req = lane_types[i % len(lane_types)]
        run_id = f"phase22-wallclock-{lane_id}-tick{i+1:02d}-{lane}"
        cmd = [
            "python3",
            "scripts/run_phase18_paper_desk_cycle.py",
            "--repo-root",
            str(repo_root),
            "--run-id",
            run_id,
            "--trigger-source",
            "scheduled",
            "--freshness-sla-seconds",
            "999999999",
            "--required-path",
            req,
        ]

        started = now_iso()
        proc = subprocess.run(cmd, cwd=str(repo_root), capture_output=True, text=True)
        ended = now_iso()

        events.append(
            {
                "tick": i + 1,
                "lane": lane,
                "run_id": run_id,
                "required_path": req,
                "started_at_utc": started,
                "ended_at_utc": ended,
                "exit_code": int(proc.returncode),
                "stdout": proc.stdout[-1000:],
                "stderr": proc.stderr[-1000:],
            }
        )

        state = {
            "lane_id": lane_id,
            "started_at_utc": events[0]["started_at_utc"] if events else now_iso(),
            "updated_at_utc": now_iso(),
            "interval_s": interval_s,
            "target_cycles": cycles,
            "completed_cycles": i + 1,
            "events": events,
        }
        state_path.write_text(json.dumps(state, indent=2, sort_keys=True) + "\n", encoding="utf-8")

        if i < cycles - 1:
            time.sleep(interval_s)

    # aggregate lane outputs
    phase20_paths = []
    phase21_paths = []
    for e in events:
        rid = e["run_id"]
        phase20_paths.append(str(repo_root / "runs" / "phase20_reliability" / rid / "decision.json"))
        phase21_paths.append(str(repo_root / "runs" / "phase21_lifecycle" / rid / "lifecycle_summary.json"))

    result = {
        "lane_id": lane_id,
        "completed_cycles": len(events),
        "interval_s": interval_s,
        "first_event_at_utc": events[0]["started_at_utc"] if events else None,
        "last_event_at_utc": events[-1]["ended_at_utc"] if events else None,
        "elapsed_seconds_approx": None,
        "events": events,
        "phase20_decisions": phase20_paths,
        "phase21_summaries": phase21_paths,
    }

    if events:
        t0 = datetime.fromisoformat(events[0]["started_at_utc"].replace("Z", "+00:00"))
        t1 = datetime.fromisoformat(events[-1]["ended_at_utc"].replace("Z", "+00:00"))
        result["elapsed_seconds_approx"] = (t1 - t0).total_seconds()

    (lane_root / "lane_result.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return result


def main() -> None:
    p = argparse.ArgumentParser(description="Run bounded real wall-clock lane for Phase22 evidence")
    p.add_argument("--repo-root", default=str(Path(__file__).resolve().parents[2]))
    p.add_argument("--lane-id", default=datetime.now(timezone.utc).strftime("phase22-wallclock-%Y%m%dT%H%M%SZ"))
    p.add_argument("--interval-s", type=int, default=15)
    p.add_argument("--cycles", type=int, default=4)
    p.add_argument("--resume", action="store_true")
    args = p.parse_args()
    out = run(Path(args.repo_root).resolve(), args.lane_id, args.interval_s, args.cycles, resume=args.resume)
    print(json.dumps(out, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
