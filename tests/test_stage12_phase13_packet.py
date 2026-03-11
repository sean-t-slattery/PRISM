import json
import os
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.prism_director.stage12 import Phase12Config, run_phase12_stress_fault
from src.prism_director.stage13 import Phase13Config, run_phase13_final_packet


def test_phase12_outputs_and_autoblock(tmp_path):
    runs_root = tmp_path / "runs"
    run_id = "RID"
    run_root = runs_root / run_id
    (run_root / "stage10_paper_desk").mkdir(parents=True)
    (run_root / "stage11").mkdir(parents=True)

    (run_root / "stage10_paper_desk" / "validation_dashboard.json").write_text(
        json.dumps({"metrics": {"realized_pnl": 0.0}}), encoding="utf-8"
    )
    (run_root / "stage11" / "UNDERPERFORMANCE_DETECTION.json").write_text(
        json.dumps({"underperforming_count": 0}), encoding="utf-8"
    )

    out = run_phase12_stress_fault(Phase12Config(stage3_run_id=run_id, runs_root=str(runs_root)))
    assert os.path.exists(os.path.join(out, "FAULT_INJECTION_MATRIX.csv"))

    with open(os.path.join(out, "AUTOBLOCK_PROOF.json"), "r", encoding="utf-8") as f:
        proof = json.load(f)
    assert proof["all_autoblocks_honored"] is True


def test_phase13_packet_build(tmp_path):
    runs_root = tmp_path / "runs"
    run_id = "RID2"
    run_root = runs_root / run_id / "stage12_stress_fault"
    run_root.mkdir(parents=True)

    (run_root / "STRESS_DASHBOARD.json").write_text(
        json.dumps({"summary": {"strict_paper_only_boundary_pass": True}}), encoding="utf-8"
    )
    (run_root / "AUTOBLOCK_PROOF.json").write_text(
        json.dumps({"all_autoblocks_honored": True}), encoding="utf-8"
    )

    packet_root = tmp_path / "packet"
    out = run_phase13_final_packet(
        Phase13Config(stage3_run_id=run_id, runs_root=str(runs_root), packet_root=str(packet_root))
    )
    assert os.path.exists(os.path.join(out, "PHASE13_MANIFEST.json"))
    with open(os.path.join(out, "PHASE13_REGISTRY.json"), "r", encoding="utf-8") as f:
        reg = json.load(f)
    assert reg["paper_only_boundary"]["strict_boundary_pass"] is True
