from __future__ import annotations

import hashlib
import unittest
from pathlib import Path

from src.prism_director.trading.artifact_requirements import (
    canonical_json,
    deterministic_artifact_id,
    deterministic_manifest_id,
    evaluate_artifact_requirements,
    load_artifact_requirement_contract,
)


CONTRACT_PATH = Path("docs/project-plan/contracts/artifact_requirement_contract.json")


def _artifact(run_id: str, artifact_type: str, payload: dict, depends_on: list[str]) -> dict:
    return {
        "artifact_id": deterministic_artifact_id(run_id, artifact_type, payload),
        "artifact_type": artifact_type,
        "payload": payload,
        "content_sha256": hashlib.sha256(
            canonical_json(payload).encode("utf-8")
        ).hexdigest(),
        "depends_on": depends_on,
    }


def valid_manifest() -> dict:
    run_id = "paper-contract-run-001"
    posterior = _artifact(
        run_id,
        "posterior",
        {"posterior_artifact_id": "posterior-fixture-001", "source_hash": "a" * 64},
        [],
    )
    decision = _artifact(
        run_id,
        "decision",
        {"decision": "NO_TRADE", "posterior_artifact_id": posterior["artifact_id"]},
        [posterior["artifact_id"]],
    )
    paper_execution = _artifact(
        run_id,
        "paper_execution",
        {
            "execution_mode": "paper",
            "decision_artifact_id": decision["artifact_id"],
            "order_placement_requested": False,
        },
        [decision["artifact_id"]],
    )
    artifacts = [posterior, decision, paper_execution]
    return {
        "run_id": run_id,
        "manifest_id": deterministic_manifest_id(run_id, artifacts),
        "mode": "paper_mode_only",
        "non_authorizing": True,
        "live_write_requested": False,
        "order_placement_requested": False,
        "artifacts": artifacts,
        "retention": {
            "immutable": True,
            "overwrite_policy": "append_or_new_artifact_id",
            "retention_class": "permanent_research_lineage",
        },
        "current_truth_update": {
            "required": True,
            "status_board_path": "docs/project-plan/STATUS_BOARD.md",
            "verification_matrix_path": "docs/project-plan/VERIFICATION_MATRIX.md",
        },
        "stale_claim_demotion": {
            "required": True,
            "stale_claims_reviewed": True,
            "historical_supersession_path": "docs/project-plan/HISTORICAL_PACKET_SUPERSESSION_2026-04-28.md",
        },
    }


class TestArtifactRequirementContract(unittest.TestCase):
    def test_contract_is_paper_mode_and_non_authorizing(self) -> None:
        contract = load_artifact_requirement_contract(CONTRACT_PATH)
        self.assertEqual(contract["schema_version"], "prism-artifact-requirement-contract-v1")
        self.assertEqual(contract["mode"], "paper_mode_only")
        self.assertTrue(contract["non_authorizing"])
        self.assertIn("order_placement", contract["does_not_authorize"])
        self.assertIn("alternate_write_paths", contract["does_not_authorize"])

    def test_valid_manifest_has_deterministic_end_to_end_lineage(self) -> None:
        result = evaluate_artifact_requirements(valid_manifest())
        self.assertEqual(result["status"], "VALID")
        self.assertTrue(result["artifact_chain_valid"])
        self.assertEqual(result["fail_reasons"], [])
        self.assertTrue(result["non_authorizing"])

    def test_nondeterministic_artifact_id_fails_closed(self) -> None:
        manifest = valid_manifest()
        manifest["artifacts"][0]["artifact_id"] = "prismart_posterior_notderived"
        result = evaluate_artifact_requirements(manifest)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("nondeterministic_artifact_id", result["fail_reasons"])

    def test_content_hash_mismatch_fails_closed(self) -> None:
        manifest = valid_manifest()
        manifest["artifacts"][1]["content_sha256"] = "0" * 64
        result = evaluate_artifact_requirements(manifest)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("content_hash_mismatch", result["fail_reasons"])

    def test_broken_lineage_fails_closed(self) -> None:
        manifest = valid_manifest()
        manifest["artifacts"][2]["depends_on"] = []
        result = evaluate_artifact_requirements(manifest)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("broken_lineage", result["fail_reasons"])

    def test_mutable_retention_fails_closed(self) -> None:
        manifest = valid_manifest()
        manifest["retention"]["immutable"] = False
        result = evaluate_artifact_requirements(manifest)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("invalid_retention", result["fail_reasons"])

    def test_missing_current_truth_update_fails_closed(self) -> None:
        manifest = valid_manifest()
        manifest.pop("current_truth_update")
        result = evaluate_artifact_requirements(manifest)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("missing_current_truth_update", result["fail_reasons"])

    def test_missing_stale_claim_demotion_fails_closed(self) -> None:
        manifest = valid_manifest()
        manifest["stale_claim_demotion"]["stale_claims_reviewed"] = False
        result = evaluate_artifact_requirements(manifest)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("missing_stale_claim_demotion", result["fail_reasons"])

    def test_live_write_request_is_rejected(self) -> None:
        manifest = valid_manifest()
        manifest["live_write_requested"] = True
        result = evaluate_artifact_requirements(manifest)
        self.assertEqual(result["status"], "BLOCKED")
        self.assertIn("live_write_requested", result["fail_reasons"])

    def test_negative_fixture_enumeration_matches_contract(self) -> None:
        contract = load_artifact_requirement_contract(CONTRACT_PATH)
        self.assertEqual(
            {case["case_id"] for case in contract["fail_closed_cases"]},
            {
                "nondeterministic_artifact_id",
                "content_hash_mismatch",
                "broken_lineage",
                "mutable_retention",
                "missing_current_truth_update",
                "missing_stale_claim_demotion",
                "live_write_request_rejection",
            },
        )


if __name__ == "__main__":
    unittest.main()
