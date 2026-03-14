from __future__ import annotations

import argparse
import json
from pathlib import Path

from lifecycle import run_lifecycle_automation


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Phase 21 lifecycle automation demo")
    p.add_argument("--repo-root", default=str(Path(__file__).resolve().parents[2]))
    p.add_argument("--run-label", default="fixture-demo")
    return p


def main() -> None:
    ns = build_parser().parse_args()
    repo_root = Path(ns.repo_root).resolve()

    fixture_evidence = [
        {
            "strategy_id": "strat_promote_alpha",
            "prior_state": "REVISE",
            "sample_size": 45,
            "pnl_mean": 0.034,
            "drawdown": 0.08,
            "hit_rate": 0.61,
            "policy_breach": False,
            "data_quality": "PASS",
            "research_ticket_open": False,
            "forward_weakness": False,
            "replay_forward_divergence": False,
            "repeated_monitor_alerts": 0,
        },
        {
            "strategy_id": "strat_demote_beta",
            "prior_state": "OPERABLE",
            "sample_size": 28,
            "pnl_mean": -0.012,
            "drawdown": 0.14,
            "hit_rate": 0.44,
            "policy_breach": False,
            "data_quality": "PASS",
            "research_ticket_open": False,
            "forward_weakness": True,
            "replay_forward_divergence": False,
            "repeated_monitor_alerts": 2,
        },
        {
            "strategy_id": "strat_quarantine_gamma",
            "prior_state": "OPERABLE",
            "sample_size": 33,
            "pnl_mean": -0.030,
            "drawdown": 0.27,
            "hit_rate": 0.39,
            "policy_breach": True,
            "data_quality": "FAIL",
            "research_ticket_open": False,
            "forward_weakness": True,
            "replay_forward_divergence": True,
            "repeated_monitor_alerts": 4,
            "failure_mode_cluster": True,
            "lineage_contradiction_count": 1,
        },
        {
            "strategy_id": "strat_route_fix_delta",
            "prior_state": "QUARANTINED",
            "sample_size": 10,
            "pnl_mean": 0.005,
            "drawdown": 0.05,
            "hit_rate": 0.51,
            "policy_breach": True,
            "data_quality": "PASS",
            "research_ticket_open": True,
            "lineage_contradiction_count": 1,
        },
    ]

    out = run_lifecycle_automation(repo_root=repo_root, evidence_rows=fixture_evidence, run_label=ns.run_label)
    print(json.dumps(out, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
