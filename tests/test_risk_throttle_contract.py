from __future__ import annotations

import json
import unittest
from pathlib import Path

from src.prism_director.trading.risk_throttles import evaluate_risk_throttles, load_risk_throttle_contract

NOW = 1_800_000_000.0
CONTRACT_PATH = Path("docs/project-plan/contracts/risk_throttle_contract.json")


def valid_candidate() -> dict:
    return {
        "run_id": "paper-risk-run-1",
        "market_id": "PAPER-MKT-RISK",
        "proposed_notional": 40.0,
        "proposed_size": 4.0,
        "existing_total_notional": 120.0,
        "existing_market_notional": 20.0,
        "open_market_count": 2,
        "account_equity": 1_000.0,
        "current_drawdown_pct": 0.01,
        "error_rate": 0.0,
        "data_generated_at_epoch_s": NOW - 60.0,
        "posterior_confidence": 0.72,
        "safe_stop": {
            "active": False,
            "requires_manual_reset": False,
            "manual_reset_completed": False,
        },
    }


class TestRiskThrottleContract(unittest.TestCase):
    def test_contract_is_fixture_only_paper_mode_and_non_authorizing(self) -> None:
        contract = load_risk_throttle_contract(CONTRACT_PATH)
        self.assertEqual(contract["schema_version"], "prism-risk-throttle-contract-v1")
        self.assertEqual(contract["mode"], "paper_mode_only")
        self.assertTrue(contract["non_authorizing"])
        self.assertEqual(contract["numeric_default_policy"], "conservative_fixture_only_placeholders_not_live_sizing")
        self.assertIn("production_position_sizing", contract["does_not_authorize"])
        self.assertIn("order_placement", contract["does_not_authorize"])
        self.assertIn("DOG_or_REST_live_validation", contract["does_not_authorize"])

    def test_valid_fixture_candidate_passes_throttles(self) -> None:
        result = evaluate_risk_throttles(valid_candidate(), now_epoch_s=NOW)
        self.assertEqual(result["status"], "THROTTLE_PASS")
        self.assertTrue(result["risk_allowed"])
        self.assertEqual(result["fail_reasons"], [])
        self.assertTrue(result["non_authorizing"])

    def test_max_notional_breach_fails_closed(self) -> None:
        candidate = valid_candidate()
        candidate["proposed_notional"] = 101.0
        result = evaluate_risk_throttles(candidate, now_epoch_s=NOW)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("max_notional_per_order_exceeded", result["fail_reasons"])

    def test_max_size_breach_fails_closed(self) -> None:
        candidate = valid_candidate()
        candidate["proposed_size"] = 10.01
        result = evaluate_risk_throttles(candidate, now_epoch_s=NOW)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("max_order_size_exceeded", result["fail_reasons"])

    def test_market_count_breach_fails_closed(self) -> None:
        candidate = valid_candidate()
        candidate["open_market_count"] = 4
        result = evaluate_risk_throttles(candidate, now_epoch_s=NOW)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("max_open_markets_exceeded", result["fail_reasons"])

    def test_concentration_breach_fails_closed(self) -> None:
        candidate = valid_candidate()
        candidate["existing_market_notional"] = 390.0
        candidate["proposed_notional"] = 20.0
        result = evaluate_risk_throttles(candidate, now_epoch_s=NOW)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("market_concentration_exceeded", result["fail_reasons"])

    def test_drawdown_breach_fails_closed(self) -> None:
        candidate = valid_candidate()
        candidate["current_drawdown_pct"] = 0.051
        result = evaluate_risk_throttles(candidate, now_epoch_s=NOW)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("drawdown_limit_exceeded", result["fail_reasons"])

    def test_stale_data_safe_stop_fails_closed(self) -> None:
        candidate = valid_candidate()
        candidate["data_generated_at_epoch_s"] = NOW - 301.0
        result = evaluate_risk_throttles(candidate, now_epoch_s=NOW)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("stale_data_safe_stop", result["fail_reasons"])

    def test_confidence_position_limit_fails_closed(self) -> None:
        candidate = valid_candidate()
        candidate["posterior_confidence"] = 0.64
        candidate["proposed_notional"] = 1.0
        result = evaluate_risk_throttles(candidate, now_epoch_s=NOW)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("confidence_position_limit_exceeded", result["fail_reasons"])

    def test_manual_reset_required_fails_closed(self) -> None:
        candidate = valid_candidate()
        candidate["safe_stop"] = {
            "active": False,
            "requires_manual_reset": True,
            "manual_reset_completed": False,
        }
        result = evaluate_risk_throttles(candidate, now_epoch_s=NOW)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("manual_reset_required_after_safe_stop", result["fail_reasons"])

    def test_contract_required_negative_fixtures_are_covered(self) -> None:
        contract = json.loads(CONTRACT_PATH.read_text())
        self.assertEqual(
            {row["case_id"] for row in contract["fail_closed_cases"]},
            {
                "max_notional_breach",
                "max_size_breach",
                "market_count_breach",
                "concentration_breach",
                "drawdown_breach",
                "stale_data_safe_stop",
                "confidence_position_limit",
                "manual_reset_required",
            },
        )


if __name__ == "__main__":
    unittest.main()
