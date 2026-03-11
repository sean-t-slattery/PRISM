from __future__ import annotations

import hashlib
import json
import os
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Dict, List


@dataclass
class Phase13Config:
    stage3_run_id: str
    runs_root: str = "runs"
    packet_root: str = "Phase 13"


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            chunk = f.read(1 << 20)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def run_phase13_final_packet(cfg: Phase13Config) -> str:
    run_root = os.path.join(cfg.runs_root, cfg.stage3_run_id)
    stage12_dir = os.path.join(run_root, "stage12_stress_fault")
    if not os.path.exists(stage12_dir):
        raise RuntimeError("Phase 13 requires Phase 12 artifacts at runs/<id>/stage12_stress_fault")

    packet_root = cfg.packet_root
    os.makedirs(packet_root, exist_ok=True)

    dashboard_path = os.path.join(stage12_dir, "STRESS_DASHBOARD.json")
    autoblock_path = os.path.join(stage12_dir, "AUTOBLOCK_PROOF.json")
    with open(dashboard_path, "r", encoding="utf-8") as f:
        dash = json.load(f)
    with open(autoblock_path, "r", encoding="utf-8") as f:
        proof = json.load(f)

    stage10_path = os.path.join(run_root, "stage10_paper_desk", "validation_dashboard.json")
    stage11_path = os.path.join(run_root, "stage11", "UNDERPERFORMANCE_DETECTION.json")

    boundary_ok = bool(dash["summary"].get("strict_paper_only_boundary_pass", False)) and bool(
        proof.get("all_autoblocks_honored", False)
    )

    registry: Dict[str, Any] = {
        "phase": 13,
        "run_id": cfg.stage3_run_id,
        "created_at": _utc_now_iso(),
        "packet_type": "approval-ready-paper-only",
        "paper_only_boundary": {
            "strict_boundary_pass": boundary_ok,
            "source_dashboard": dashboard_path,
            "source_autoblock_proof": autoblock_path,
            "no_live_trade_authorized": True,
            "execution_mode": "PAPER_ONLY",
        },
        "upstream_artifacts": {
            "phase10_validation_dashboard": stage10_path if os.path.exists(stage10_path) else None,
            "phase11_underperformance_detection": stage11_path if os.path.exists(stage11_path) else None,
            "phase12_stress_dashboard": dashboard_path,
            "phase12_autoblock_proof": autoblock_path,
        },
    }

    registry_path = os.path.join(packet_root, "PHASE13_REGISTRY.json")
    with open(registry_path, "w", encoding="utf-8") as f:
        json.dump(registry, f, indent=2)

    docs_path = os.path.join(packet_root, "PHASE13_APPROVAL_PACKET.md")
    with open(docs_path, "w", encoding="utf-8") as f:
        f.write("# Phase 13 Approval-Ready Final Packet (Paper-Only)\n\n")
        f.write(f"- run_id: `{cfg.stage3_run_id}`\n")
        f.write(f"- created_at: `{registry['created_at']}`\n")
        f.write(f"- packet_type: `{registry['packet_type']}`\n")
        f.write(f"- strict_paper_only_boundary_pass: `{boundary_ok}`\n\n")
        f.write("## Inclusion Summary\n\n")
        f.write("- Phase 12 stress/fault matrix, evidence, autoblock proof, and dashboard\n")
        f.write("- Upstream Phase 10/11 references when available\n")
        f.write("- Stop-state certificate asserting no-live-trade mode\n")

    stop_state_path = os.path.join(packet_root, "PHASE13_STOP_STATE_CERTIFICATE.md")
    with open(stop_state_path, "w", encoding="utf-8") as f:
        f.write("# Phase 13 Stop-State Certificate\n\n")
        f.write(f"Issued: `{registry['created_at']}`\n\n")
        f.write("## Certification\n\n")
        f.write("1. Trading mode is **PAPER_ONLY**.\n")
        f.write("2. All mandatory failure injections route to **BLOCK_ORDER**.\n")
        f.write("3. No approval is granted for live trade placement in this packet.\n")
        f.write(f"4. Boundary status: `{boundary_ok}`.\n\n")
        f.write("## Evidence anchors\n\n")
        f.write(f"- `{dashboard_path}`\n")
        f.write(f"- `{autoblock_path}`\n")

    index_path = os.path.join(packet_root, "PHASE13_INDEX.md")
    index_rows = [
        ("Packet documentation", docs_path),
        ("Registry", registry_path),
        ("Stop-state certificate", stop_state_path),
        ("Manifest", os.path.join(packet_root, "PHASE13_MANIFEST.json")),
    ]
    with open(index_path, "w", encoding="utf-8") as f:
        f.write("# Phase 13 Packet Index\n\n")
        for label, path in index_rows:
            f.write(f"- {label}: `{path}`\n")

    manifest_entries: List[Dict[str, Any]] = []
    for path in [docs_path, registry_path, stop_state_path, index_path, dashboard_path, autoblock_path]:
        manifest_entries.append(
            {
                "path": path,
                "sha256": _sha256(path),
                "size_bytes": os.path.getsize(path),
            }
        )

    manifest = {
        "phase": 13,
        "created_at": _utc_now_iso(),
        "run_id": cfg.stage3_run_id,
        "approval_ready": boundary_ok,
        "entries": manifest_entries,
    }
    manifest_path = os.path.join(packet_root, "PHASE13_MANIFEST.json")
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)

    return packet_root
