from __future__ import annotations

import json
import os
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Dict, List


@dataclass
class Stage5Config:
    run_id: str
    runs_root: str = "runs"


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def run_stage5_optimization(*, cfg: Stage5Config) -> str:
    """Stage 5: convert Stage 4 findings into versioned, auditable proposals.

    Writes to:
      runs/<run_id>/stage5/
        OPTIMIZATION_PROPOSAL_SET.md
        STAGING_COMPARISON_RESULTS.csv (placeholder)
        PROMOTION_DECISIONS.md
        WORKFLOW_CHANGELOG.md

    No live API calls.
    """

    run_root = os.path.join(cfg.runs_root, cfg.run_id)
    stage4_dir = os.path.join(run_root, "stage4")
    stage5_dir = os.path.join(run_root, "stage5")
    os.makedirs(stage5_dir, exist_ok=True)

    proposals_path = os.path.join(stage4_dir, "WORKFLOW_IMPROVEMENT_PROPOSALS.json")
    proposals = {}
    if os.path.exists(proposals_path):
        proposals = json.load(open(proposals_path, "r", encoding="utf-8"))

    md_path = os.path.join(stage5_dir, "OPTIMIZATION_PROPOSAL_SET.md")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write("# Stage 5 — Optimization proposal set\n\n")
        f.write(f"- run_id: {cfg.run_id}\n")
        f.write(f"- created_at: {_utc_now_iso()}\n\n")
        f.write("## Inputs\n\n")
        f.write(f"- Stage 4 proposals: {os.path.relpath(proposals_path, run_root) if proposals_path else '(none)'}\n\n")
        f.write("## Proposal list\n\n")
        for p in proposals.get("proposals", []):
            f.write(f"### {p.get('id')} — {p.get('title')}\n\n")
            f.write(f"- motivation: {p.get('motivation')}\n")
            f.write(f"- risk: {p.get('risk')}\n\n")
        if not proposals.get("proposals"):
            f.write("(No proposals found; Stage 4 may not have produced proposals.)\n")

    # Placeholders for controlled promotion loop
    with open(os.path.join(stage5_dir, "STAGING_COMPARISON_RESULTS.csv"), "w", encoding="utf-8") as f:
        f.write("proposal_id,metric,baseline_value,challenger_value,notes\n")

    with open(os.path.join(stage5_dir, "PROMOTION_DECISIONS.md"), "w", encoding="utf-8") as f:
        f.write("# Promotion decisions (Stage 5)\n\n")
        f.write(f"- run_id: {cfg.run_id}\n")
        f.write(f"- created_at: {_utc_now_iso()}\n\n")
        f.write("(Draft: fill after staging comparisons.)\n")

    with open(os.path.join(stage5_dir, "WORKFLOW_CHANGELOG.md"), "w", encoding="utf-8") as f:
        f.write("# Workflow changelog (Stage 5)\n\n")
        f.write("(Draft: append entries when proposals are promoted.)\n")

    return stage5_dir
