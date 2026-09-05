#!/usr/bin/env python3
"""Create an exact A0 inventory of legacy mutation surfaces and run artifacts.

The command is read-only. It inventories historical run directories rather
than deleting, relabeling, or trusting them as evidence.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


REPO_ROOT = Path(__file__).resolve().parents[2]
HISTORICAL_PREFIXES = ("kalshi-demo", "kalshi-prod", "prism-overhaul-real-demo")


def build_inventory(root: Path = REPO_ROOT) -> dict[str, Any]:
    run_root = root / "runs"
    historical_runs = []
    if run_root.exists():
        for child in sorted(run_root.iterdir(), key=lambda item: item.name):
            if child.is_dir() and child.name.startswith(HISTORICAL_PREFIXES):
                historical_runs.append(
                    {
                        "path": child.relative_to(root).as_posix(),
                        "disposition": "HISTORICAL_ONLY_NO_ALPHA_OR_READINESS_CLAIM",
                    }
                )
    return {
        "artifact_type": "A0_WRITE_SURFACE_INVENTORY",
        "program_state": "ALPHA_REBUILD_RESEARCH_AND_READ_ONLY",
        "connector_methods": [
            {
                "path": "src/prism_kalshi_live/connectors/kalshi_rest.py",
                "methods": ["create_order", "cancel_order", "decrease_order"],
                "disposition": "RETIRED_FAIL_CLOSED_STUBS",
            }
        ],
        "legacy_entrypoints": [
            "scripts/kalshi/run_demo_corrected_trade_cycle.py",
            "scripts/kalshi/run_demo_stage_d_program.py",
            "scripts/kalshi/run_demo_websocket_fill_cycle.py",
            "scripts/kalshi/run_demo_write_validation.py",
            "scripts/kalshi/run_prod_bounded_live_cycle.py",
            "scripts/kalshi/run_restricted_demo_campaign.py",
            "scripts/kalshi/run_unrestricted_demo_ladder.py",
        ],
        "read_only_or_test_only_entrypoints": [
            "scripts/alpha_rebuild/probe_kalshi_v2_readonly_runtime.py",
            "scripts/alpha_rebuild/validate_idempotency_contract.py",
            "scripts/alpha_rebuild/validate_kalshi_v2_readonly_contract.py",
            "scripts/run_prism_driven_demo_validation.py",
            "scripts/kalshi/run_demo_write_smoke_gated.py",
            "scripts/kalshi/run_demo_write_gate_negative_tests.py",
            "scripts/kalshi/run_demo_auth_diagnose.py",
            "scripts/kalshi/run_demo_auth_verification.py",
            "scripts/kalshi/run_demo_read_only_smoke.py",
            "scripts/kalshi/run_prod_read_only_verification.py",
            "scripts/kalshi/run_prod_shadow_mode.py",
        ],
        "retired_environment_switches": [
            "KALSHI_DEMO_WRITE_ENABLE",
            "KALSHI_DEMO_WRITE_APPROVAL_TOKEN",
            "KALSHI_LIVE_WRITE_ENABLE",
            "KALSHI_LIVE_WRITE_APPROVAL_TOKEN",
            "PRISM_REQUIRE_DECISION_ARTIFACT",
        ],
        "historical_runs": historical_runs,
        "historical_run_count": len(historical_runs),
        "historical_run_rule": "Every listed run is chronology only; no run promotes alpha, API compatibility, or write authority.",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Inventory retired PRISM write surfaces and historical run directories.")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    inventory = build_inventory()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(inventory, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(inventory, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
