from __future__ import annotations

import json
import unittest
from pathlib import Path

from src.prism_director.trading.monitoring_invariants import (
    evaluate_monitoring_invariants,
    load_monitoring_invariant_contract,
)

NOW = 1_800_000_000.0
CONTRACT_PATH = Path("docs/project-plan/contracts/monitoring_invariant_contract.json")


def valid_snapshot() -> dict:
    return {
        "run_id": "paper-monitor-run-1",
        "monitor_snapshot_id": "mon_fixture_001",
        "heartbeat": {"last_seen_epoch_s": NOW - 30.0},
        "reconciliation": {"status": "PASS", "mismatch_count": 0},
        "feed": {"last_update_epoch_s": NOW - 45.0, "contradiction_score": 0.01},
        "runtime": {"status": "OK"},
        "alerts": {"error_rate": 0.0, "open_alert_count": 0},
        "safe_stop": {
            "active": False,
            "requires_manual_reset": False,
            "manual_reset_completed": False,
        },
    }


class TestMonitoringInvariantContract(unittest.TestCase):
    def test_contract_is_paper_mode_and_non_authorizing(self) -> None:
        contract = load_monitoring_invariant_contract(CONTRACT_PATH)
        self.assertEqual(contract["schema_version"], "prism-monitoring-invariant-contract-v1")
        self.assertEqual(contract["mode"], "paper_mode_only")
        self.assertTrue(contract["non_authorizing"])
        self.assertIn("order_placement", contract["does_not_authorize"])
        self.assertIn("alternate_write_paths", contract["does_not_authorize"])
        self.assertIn("DOG_or_REST_live_validation", contract["does_not_authorize"])

    def test_valid_snapshot_is_ok(self) -> None:
        result = evaluate_monitoring_invariants(valid_snapshot(), now_epoch_s=NOW)
        self.assertEqual(result["status"], "OK")
        self.assertTrue(result["monitoring_ok"])
        self.assertTrue(result["allow_strategy_output"])
        self.assertFalse(result["manual_reset_required"])
        self.assertEqual(result["fail_reasons"], [])
        self.assertTrue(result["non_authorizing"])

    def test_stale_heartbeat_blocks(self) -> None:
        snapshot = valid_snapshot()
        snapshot["heartbeat"]["last_seen_epoch_s"] = NOW - 121.0
        result = evaluate_monitoring_invariants(snapshot, now_epoch_s=NOW)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertFalse(result["allow_strategy_output"])
        self.assertIn("stale_heartbeat", result["fail_reasons"])

    def test_reconciliation_mismatch_blocks(self) -> None:
        snapshot = valid_snapshot()
        snapshot["reconciliation"] = {"status": "FAIL", "mismatch_count": 2}
        result = evaluate_monitoring_invariants(snapshot, now_epoch_s=NOW)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("reconciliation_mismatch", result["fail_reasons"])

    def test_feed_contradiction_alerts(self) -> None:
        snapshot = valid_snapshot()
        snapshot["feed"]["contradiction_score"] = 0.21
        result = evaluate_monitoring_invariants(snapshot, now_epoch_s=NOW)
        self.assertEqual(result["status"], "ALERT")
        self.assertTrue(result["allow_strategy_output"])
        self.assertIn("feed_contradiction_alert", result["fail_reasons"])

    def test_degraded_runtime_degrades(self) -> None:
        snapshot = valid_snapshot()
        snapshot["runtime"]["status"] = "DEGRADED"
        result = evaluate_monitoring_invariants(snapshot, now_epoch_s=NOW)
        self.assertEqual(result["status"], "DEGRADED")
        self.assertTrue(result["degraded_mode"])
        self.assertTrue(result["allow_strategy_output"])
        self.assertIn("runtime_degraded", result["fail_reasons"])

    def test_blocked_runtime_blocks(self) -> None:
        snapshot = valid_snapshot()
        snapshot["runtime"]["status"] = "BLOCKED"
        result = evaluate_monitoring_invariants(snapshot, now_epoch_s=NOW)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertFalse(result["allow_strategy_output"])
        self.assertIn("runtime_blocked", result["fail_reasons"])

    def test_unauthorized_runtime_blocks_strategy_output(self) -> None:
        snapshot = valid_snapshot()
        snapshot["runtime"]["status"] = "UNAUTHORIZED"
        result = evaluate_monitoring_invariants(snapshot, now_epoch_s=NOW)
        self.assertEqual(result["status"], "UNAUTHORIZED")
        self.assertFalse(result["allow_strategy_output"])
        self.assertIn("runtime_unauthorized", result["fail_reasons"])

    def test_alert_threshold_alerts(self) -> None:
        snapshot = valid_snapshot()
        snapshot["alerts"]["error_rate"] = 0.021
        result = evaluate_monitoring_invariants(snapshot, now_epoch_s=NOW)
        self.assertEqual(result["status"], "ALERT")
        self.assertIn("alert_threshold_exceeded", result["fail_reasons"])

    def test_safe_stop_transition_requires_manual_reset(self) -> None:
        snapshot = valid_snapshot()
        snapshot["safe_stop"] = {
            "active": True,
            "requires_manual_reset": True,
            "manual_reset_completed": False,
        }
        result = evaluate_monitoring_invariants(snapshot, now_epoch_s=NOW)
        self.assertEqual(result["status"], "SAFE_STOP")
        self.assertFalse(result["allow_strategy_output"])
        self.assertTrue(result["manual_reset_required"])
        self.assertIn("safe_stop_active", result["fail_reasons"])
        self.assertIn("manual_reset_required", result["fail_reasons"])

    def test_contract_required_negative_fixtures_are_covered(self) -> None:
        contract = json.loads(CONTRACT_PATH.read_text())
        self.assertEqual(
            {row["case_id"] for row in contract["fail_closed_cases"]},
            {
                "stale_heartbeat",
                "reconciliation_mismatch",
                "feed_contradiction",
                "degraded_runtime",
                "blocked_runtime",
                "unauthorized_runtime",
                "alert_threshold",
                "safe_stop_transition",
            },
        )


if __name__ == "__main__":
    unittest.main()
