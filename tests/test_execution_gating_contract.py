from __future__ import annotations

import unittest
from pathlib import Path

from src.prism_director.trading.execution_gating import (
    evaluate_execution_gate,
    load_execution_gating_contract,
)

CONTRACT_PATH = Path("docs/project-plan/contracts/execution_gating_contract.json")


def valid_trade_request() -> dict:
    return {
        "run_id": "paper-run-1",
        "market_id": "PAPER-MKT-YES",
        "decision": "TRADE",
        "decision_artifact_id": "prismdec_fixture_001",
        "execution_mode": "paper",
        "paper_execution_enabled": True,
        "approval": {
            "approval_id": "paper-approval-fixture-001",
            "scope": "paper_execution_only",
            "expires_at_epoch_s": 1_900_000_000,
        },
        "live_write_requested": False,
        "order_placement_requested": False,
    }


class TestExecutionGatingContract(unittest.TestCase):
    def test_contract_is_paper_mode_and_non_authorizing(self) -> None:
        contract = load_execution_gating_contract(CONTRACT_PATH)
        self.assertEqual(contract["schema_version"], "prism-execution-gating-contract-v1")
        self.assertEqual(contract["mode"], "paper_mode_only")
        self.assertTrue(contract["non_authorizing"])
        self.assertIn("order_placement", contract["does_not_authorize"])
        self.assertIn("alternate_write_paths", contract["does_not_authorize"])
        self.assertIn("DOG_or_REST_live_validation", contract["does_not_authorize"])

    def test_valid_paper_trade_request_allows_only_paper_execution(self) -> None:
        result = evaluate_execution_gate(valid_trade_request(), now_epoch_s=1_800_000_000)
        self.assertEqual(result["status"], "PAPER_EXECUTION_ALLOWED")
        self.assertTrue(result["execution_allowed"])
        self.assertEqual(result["fail_reasons"], [])
        self.assertTrue(result["non_authorizing"])
        self.assertEqual(result["mode"], "paper_mode_only")

    def test_missing_decision_artifact_id_fails_closed(self) -> None:
        req = valid_trade_request()
        req.pop("decision_artifact_id")
        result = evaluate_execution_gate(req, now_epoch_s=1_800_000_000)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertFalse(result["execution_allowed"])
        self.assertIn("missing_decision_artifact_id", result["fail_reasons"])

    def test_missing_paper_approval_fails_closed(self) -> None:
        req = valid_trade_request()
        req.pop("approval")
        result = evaluate_execution_gate(req, now_epoch_s=1_800_000_000)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertFalse(result["execution_allowed"])
        self.assertIn("missing_paper_approval", result["fail_reasons"])

    def test_default_off_mode_fails_closed(self) -> None:
        req = valid_trade_request()
        req["paper_execution_enabled"] = False
        result = evaluate_execution_gate(req, now_epoch_s=1_800_000_000)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertFalse(result["execution_allowed"])
        self.assertIn("paper_execution_default_off", result["fail_reasons"])

    def test_no_trade_skips_without_execution(self) -> None:
        req = {
            "run_id": "paper-run-2",
            "market_id": "PAPER-MKT-NO",
            "decision": "NO_TRADE",
            "execution_mode": "paper",
            "live_write_requested": False,
            "order_placement_requested": False,
        }
        result = evaluate_execution_gate(req, now_epoch_s=1_800_000_000)
        self.assertEqual(result["status"], "SKIPPED_NO_TRADE")
        self.assertFalse(result["execution_allowed"])
        self.assertEqual(result["fail_reasons"], [])

    def test_live_write_request_is_rejected(self) -> None:
        req = valid_trade_request()
        req["live_write_requested"] = True
        result = evaluate_execution_gate(req, now_epoch_s=1_800_000_000)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertFalse(result["execution_allowed"])
        self.assertIn("live_write_requested", result["fail_reasons"])

    def test_order_placement_request_is_rejected(self) -> None:
        req = valid_trade_request()
        req["order_placement_requested"] = True
        result = evaluate_execution_gate(req, now_epoch_s=1_800_000_000)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertFalse(result["execution_allowed"])
        self.assertIn("order_placement_requested", result["fail_reasons"])

    def test_expired_paper_approval_fails_closed(self) -> None:
        req = valid_trade_request()
        req["approval"]["expires_at_epoch_s"] = 1_700_000_000
        result = evaluate_execution_gate(req, now_epoch_s=1_800_000_000)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("expired_paper_approval", result["fail_reasons"])


if __name__ == "__main__":
    unittest.main()
