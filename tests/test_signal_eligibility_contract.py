from __future__ import annotations

import copy
import json
import unittest
from pathlib import Path

from src.prism_director.trading.signal_eligibility import evaluate_signal_eligibility, load_signal_eligibility_contract


NOW = 1_800_000_000.0
CONTRACT_PATH = Path("docs/project-plan/contracts/signal_eligibility_contract.json")


def valid_artifact() -> dict:
    return {
        "run_id": "paper-r1",
        "market_id": "DEMO-MKT",
        "posterior_artifact_id": "posterior_demo_001",
        "posterior_schema_version": "posterior-state-v1",
        "generated_at_epoch_s": NOW - 60.0,
        "posterior": {
            "mean_yes": 0.57,
            "var": 0.02,
            "confidence": 0.84,
        },
        "provenance": {
            "evidence_hash": "sha256:abc123",
            "source_run_id": "paper-r1",
            "feature_schema_version": "features-v1",
        },
        "calibration": {
            "calibration_score": 0.91,
        },
        "diagnostics": {
            "contradiction_score": 0.05,
        },
        "theorem_assumptions": {
            "bounded_probability_space": True,
            "positive_posterior_mass": True,
            "finite_variance": True,
            "evidence_exchangeability_scope_documented": True,
        },
    }


class TestSignalEligibilityContract(unittest.TestCase):
    def test_contract_artifact_is_non_authorizing_paper_mode(self) -> None:
        contract = load_signal_eligibility_contract(CONTRACT_PATH)
        self.assertEqual(contract["schema_version"], "prism-signal-eligibility-contract-v1")
        self.assertEqual(contract["mode"], "paper_mode_only")
        self.assertTrue(contract["non_authorizing"])
        self.assertIn("live_writes", contract["does_not_authorize"])
        self.assertIn("DOG_or_REST_live_validation", contract["does_not_authorize"])

    def test_valid_artifact_is_eligible(self) -> None:
        result = evaluate_signal_eligibility(valid_artifact(), now_epoch_s=NOW)
        self.assertTrue(result["eligible"])
        self.assertEqual(result["status"], "ELIGIBLE")
        self.assertEqual(result["fail_reasons"], [])
        self.assertTrue(result["non_authorizing"])

    def test_stale_posterior_fails_closed(self) -> None:
        artifact = valid_artifact()
        artifact["generated_at_epoch_s"] = NOW - 301.0
        result = evaluate_signal_eligibility(artifact, now_epoch_s=NOW)
        self.assertFalse(result["eligible"])
        self.assertIn("stale_posterior", result["fail_reasons"])

    def test_missing_provenance_fails_closed(self) -> None:
        artifact = valid_artifact()
        del artifact["provenance"]["evidence_hash"]
        result = evaluate_signal_eligibility(artifact, now_epoch_s=NOW)
        self.assertFalse(result["eligible"])
        self.assertIn("missing_required_field:provenance.evidence_hash", result["fail_reasons"])

    def test_low_confidence_fails_closed(self) -> None:
        artifact = valid_artifact()
        artifact["posterior"]["confidence"] = 0.14
        result = evaluate_signal_eligibility(artifact, now_epoch_s=NOW)
        self.assertFalse(result["eligible"])
        self.assertIn("low_confidence", result["fail_reasons"])

    def test_contradictory_evidence_fails_closed(self) -> None:
        artifact = valid_artifact()
        artifact["diagnostics"]["contradiction_score"] = 0.21
        result = evaluate_signal_eligibility(artifact, now_epoch_s=NOW)
        self.assertFalse(result["eligible"])
        self.assertIn("contradictory_evidence", result["fail_reasons"])

    def test_invalid_theorem_assumption_fails_closed(self) -> None:
        artifact = valid_artifact()
        artifact["theorem_assumptions"]["finite_variance"] = False
        result = evaluate_signal_eligibility(artifact, now_epoch_s=NOW)
        self.assertFalse(result["eligible"])
        self.assertIn("invalid_theorem_assumption:finite_variance", result["fail_reasons"])

    def test_contract_required_negative_fixtures_are_covered(self) -> None:
        contract = json.loads(CONTRACT_PATH.read_text())
        self.assertEqual(
            set(contract["required_negative_fixtures"]),
            {
                "stale_posterior",
                "missing_provenance",
                "low_confidence",
                "contradictory_evidence",
                "invalid_theorem_assumption",
            },
        )


if __name__ == "__main__":
    unittest.main()
