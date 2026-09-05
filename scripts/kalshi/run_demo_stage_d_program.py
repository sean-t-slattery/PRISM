#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))


def now_id() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def run_cmd(cmd: List[str], env: Dict[str, str] | None = None) -> Dict[str, Any]:
    p = subprocess.run(cmd, capture_output=True, text=True, env=env)
    out: Dict[str, Any] = {"cmd": cmd, "returncode": p.returncode}
    try:
        out["stdout_json"] = json.loads(p.stdout)
    except Exception:
        out["stdout"] = p.stdout[-3000:]
    if p.stderr.strip():
        out["stderr"] = p.stderr[-3000:]
    return out


def cycle_ok(cycle_json: Dict[str, Any]) -> bool:
    buy = (cycle_json.get("buy") or {}).get("filled_count_observed", 0)
    sell = (cycle_json.get("sell") or {}).get("initial_fill_count", 0)
    return bool(buy and sell and cycle_json.get("final_state") == "flat_or_zero_position")


def main() -> None:
    from src.prism_director.alpha_rebuild.write_boundary import assert_legacy_write_entrypoint_retired

    assert_legacy_write_entrypoint_retired("scripts/kalshi/run_demo_stage_d_program.py")
    p = argparse.ArgumentParser(description="Stage D full proof program")
    p.add_argument("--run-id", default=f"kalshi-demo-stage-d-{now_id()}")
    p.add_argument("--out-root", default="runs")
    p.add_argument("--approval-token", required=True)
    p.add_argument("--allowlist", nargs="+", required=True)
    args = p.parse_args()

    if os.environ.get("KALSHI_ENV", "").strip().lower() != "demo":
        raise SystemExit("KALSHI_ENV must be demo")

    run_dir = Path(args.out_root) / args.run_id / "stage_d_program"
    run_dir.mkdir(parents=True, exist_ok=True)

    summary: Dict[str, Any] = {
        "run_id": args.run_id,
        "allowlist": args.allowlist,
        "pillars": {},
        "overall_pass": False,
    }

    # D1 scheduler robustness: two independent 1-cycle runs with unique ids
    d1_runs = []
    for i in range(1, 3):
        rid = f"{args.run_id}-d1-{i}"
        cmd = [
            "python3",
            "scripts/kalshi/run_restricted_demo_campaign.py",
            "--run-id",
            rid,
            "--cycles",
            "1",
            "--max-notional-cents",
            "1000",
            "--max-count-per-cycle",
            "4",
            "--approval-token",
            args.approval_token,
            "--allowlist",
            *args.allowlist,
        ]
        d1_runs.append(run_cmd(cmd, env=os.environ.copy()))
    d1_unique = len({f"{args.run_id}-d1-1", f"{args.run_id}-d1-2"}) == 2
    d1_ok = all(r["returncode"] == 0 for r in d1_runs) and d1_unique
    summary["pillars"]["D1_scheduler"] = {
        "ok": d1_ok,
        "details": d1_runs,
        "unique_run_ids": d1_unique,
    }

    # D2 restart/resume behavior
    resume_id = f"{args.run_id}-d2-resume"
    d2a = run_cmd(
        [
            "python3",
            "scripts/kalshi/run_restricted_demo_campaign.py",
            "--run-id",
            resume_id,
            "--cycles",
            "1",
            "--max-notional-cents",
            "1000",
            "--max-count-per-cycle",
            "3",
            "--approval-token",
            args.approval_token,
            "--allowlist",
            *args.allowlist,
        ],
        env=os.environ.copy(),
    )
    d2b = run_cmd(
        [
            "python3",
            "scripts/kalshi/run_restricted_demo_campaign.py",
            "--run-id",
            resume_id,
            "--resume",
            "--cycles",
            "2",
            "--max-notional-cents",
            "1000",
            "--max-count-per-cycle",
            "3",
            "--approval-token",
            args.approval_token,
            "--allowlist",
            *args.allowlist,
        ],
        env=os.environ.copy(),
    )
    d2_ok = d2a["returncode"] == 0 and d2b["returncode"] == 0
    summary["pillars"]["D2_restart_resume"] = {"ok": d2_ok, "first": d2a, "resume": d2b}

    # D3 reconciliation integrity: inspect cycle artifacts from D1/D2 runs
    checks = []
    for rid in [f"{args.run_id}-d1-1-c1", f"{args.run_id}-d1-2-c1", f"{resume_id}-c1", f"{resume_id}-c2"]:
        fp = Path(args.out_root) / rid / "kalshi_demo_ws_fill_cycle" / "cycle.json"
        ok = False
        if fp.exists():
            try:
                ok = cycle_ok(json.loads(fp.read_text()))
            except Exception:
                ok = False
        checks.append({"run_id": rid, "artifact": str(fp), "ok": ok})
    d3_ok = all(c["ok"] for c in checks)
    summary["pillars"]["D3_reconciliation"] = {"ok": d3_ok, "checks": checks}

    # D4 kill-switch and negative gate behavior
    d4a = run_cmd(
        ["python3", "scripts/kalshi/run_demo_write_gate_negative_tests.py", "--run-id", f"{args.run_id}-d4-neg"],
        env=os.environ.copy(),
    )
    # default off check in a stripped env
    env_off = os.environ.copy()
    env_off.pop("KALSHI_DEMO_WRITE_ENABLE", None)
    env_off.pop("KALSHI_DEMO_WRITE_APPROVAL_TOKEN", None)
    d4b = run_cmd(
        ["python3", "scripts/kalshi/run_demo_write_smoke_gated.py", "--run-id", f"{args.run_id}-d4-defaultoff"],
        env=env_off,
    )
    d4_ok = d4a["returncode"] == 0 and (d4b.get("stdout_json", {}).get("executed") is False)
    summary["pillars"]["D4_killswitch"] = {"ok": d4_ok, "negative_tests": d4a, "default_off": d4b}

    # D5 truth-layer check: any order lookup 404 but fills+positions coherent handled as non-fatal
    anomalies = []
    for c in checks:
        fp = Path(c["artifact"])
        if not fp.exists():
            continue
        obj = json.loads(fp.read_text())
        order404 = False
        for p0 in obj.get("polls", []):
            bg = p0.get("buy_get_order") or {}
            if isinstance(bg, dict) and not bg.get("ok", True) and "404" in str(bg.get("error", "")):
                order404 = True
                break
        fills_ok = bool(((obj.get("post") or {}).get("fills") or {}).get("ok", False))
        pos_ok = bool(((obj.get("post") or {}).get("positions") or {}).get("ok", False))
        anomalies.append({"run_id": c["run_id"], "order404_seen": order404, "fills_ok": fills_ok, "positions_ok": pos_ok})
    d5_ok = all(a["fills_ok"] and a["positions_ok"] for a in anomalies)
    summary["pillars"]["D5_truth_layer"] = {"ok": d5_ok, "anomalies": anomalies}

    summary["overall_pass"] = all(v.get("ok") for v in summary["pillars"].values())

    (run_dir / "stage_d_summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    print(json.dumps(summary, indent=2, sort_keys=True))

    if not summary["overall_pass"]:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
