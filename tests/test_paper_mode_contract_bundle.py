from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from src.prism_director.trading.paper_mode_contract_bundle import (
    CREDENTIAL_ENVIRONMENT_VARIABLES,
    build_paper_mode_bundle_fixture,
    credential_environment_present,
    load_paper_mode_contract_bundle,
    run_paper_mode_contract_bundle,
)


CONTRACT_PATH = Path("docs/project-plan/contracts/paper_mode_contract_bundle.json")
RUNNER_PATH = Path("scripts/run_paper_mode_contract_bundle.py")


class TestPaperModeContractBundle(unittest.TestCase):
    def test_contract_is_credential_free_paper_mode_and_non_authorizing(self) -> None:
        contract = load_paper_mode_contract_bundle(CONTRACT_PATH)
        self.assertEqual(contract["schema_version"], "prism-paper-mode-contract-bundle-v1")
        self.assertEqual(contract["mode"], "paper_mode_only")
        self.assertTrue(contract["non_authorizing"])
        self.assertEqual(contract["required_absent_environment_variables"], list(CREDENTIAL_ENVIRONMENT_VARIABLES))
        self.assertIn("order_placement", contract["does_not_authorize"])

    def test_credential_free_bundle_passes_all_required_contracts(self) -> None:
        result = run_paper_mode_contract_bundle(environ={})
        self.assertEqual(result["status"], "PASS")
        self.assertTrue(result["bundle_passed"])
        self.assertEqual(result["credential_variables_present"], [])
        self.assertTrue(result["cross_contract_lineage_valid"])
        self.assertTrue(result["non_authorizing"])
        self.assertEqual(
            {name: check["status"] for name, check in result["checks"].items()},
            {
                "signal_eligibility": "ELIGIBLE",
                "theorem_assumption_mapping": "PASS",
                "execution_gating": "PAPER_EXECUTION_ALLOWED",
                "risk_throttles": "THROTTLE_PASS",
                "monitoring_invariants": "OK",
                "artifact_requirements": "VALID",
            },
        )

    def test_present_credential_environment_fails_closed_without_reading_values(self) -> None:
        result = run_paper_mode_contract_bundle(environ={"KALSHI_KEY_ID": "present"})
        self.assertEqual(result["status"], "BLOCKED")
        self.assertFalse(result["bundle_passed"])
        self.assertEqual(result["credential_variables_present"], ["KALSHI_KEY_ID"])
        self.assertIn("credential_environment_present", result["fail_reasons"])

    def test_fixture_links_signal_decision_and_paper_execution(self) -> None:
        fixture = build_paper_mode_bundle_fixture(1_800_000_000.0)
        artifacts = fixture["artifact_manifest"]["artifacts"]
        self.assertEqual(
            fixture["signal_artifact"]["posterior_artifact_id"],
            artifacts[0]["payload"]["posterior_artifact_id"],
        )
        self.assertEqual(
            fixture["execution_request"]["decision_artifact_id"],
            artifacts[1]["payload"]["decision_artifact_id"],
        )
        self.assertEqual(
            fixture["execution_request"]["decision_artifact_id"],
            artifacts[2]["payload"]["decision_artifact_id"],
        )

    def test_runner_writes_pass_artifact_when_credentials_are_unset(self) -> None:
        environment = {
            key: value
            for key, value in os.environ.items()
            if key not in CREDENTIAL_ENVIRONMENT_VARIABLES
        }
        with tempfile.TemporaryDirectory() as temporary_directory:
            output_path = Path(temporary_directory) / "bundle.json"
            completed = subprocess.run(
                [sys.executable, str(RUNNER_PATH), "--out", str(output_path)],
                env=environment,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(completed.returncode, 0, completed.stderr)
            result = json.loads(output_path.read_text(encoding="utf-8"))
        self.assertEqual(result["status"], "PASS")
        self.assertTrue(result["bundle_passed"])

    def test_runner_writes_blocked_artifact_when_credentials_are_present(self) -> None:
        environment = dict(os.environ)
        environment["KALSHI_KEY_ID"] = "present"
        with tempfile.TemporaryDirectory() as temporary_directory:
            output_path = Path(temporary_directory) / "bundle.json"
            completed = subprocess.run(
                [sys.executable, str(RUNNER_PATH), "--out", str(output_path)],
                env=environment,
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(completed.returncode, 2, completed.stderr)
            result = json.loads(output_path.read_text(encoding="utf-8"))
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("credential_environment_present", result["fail_reasons"])


if __name__ == "__main__":
    unittest.main()
