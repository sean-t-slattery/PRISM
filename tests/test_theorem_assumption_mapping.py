from __future__ import annotations

import copy
import json
import tempfile
import unittest
from pathlib import Path

from src.prism_director.trading.signal_eligibility import REQUIRED_THEOREM_ASSUMPTIONS
from src.prism_director.trading.theorem_assumption_mapping import (
    load_theorem_assumption_mapping,
    verify_theorem_assumption_mapping,
)

MAPPING_PATH = Path("docs/project-plan/contracts/theorem_assumption_signal_mapping.json")
SIGNAL_CONTRACT_PATH = Path("docs/project-plan/contracts/signal_eligibility_contract.json")


class TestTheoremAssumptionMapping(unittest.TestCase):
    def test_mapping_artifact_is_paper_mode_and_non_authorizing(self) -> None:
        mapping = load_theorem_assumption_mapping(MAPPING_PATH)
        self.assertEqual(mapping["schema_version"], "prism-theorem-assumption-signal-mapping-v1")
        self.assertEqual(mapping["mode"], "paper_mode_only")
        self.assertTrue(mapping["non_authorizing"])
        self.assertIn("live_writes", mapping["does_not_authorize"])
        self.assertIn("DOG_or_REST_live_validation", mapping["does_not_authorize"])

    def test_every_promoted_assumption_has_field_pass_value_and_artifact_location(self) -> None:
        result = verify_theorem_assumption_mapping(
            mapping_path=MAPPING_PATH,
            signal_contract_path=SIGNAL_CONTRACT_PATH,
        )
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["failures"], [])
        self.assertEqual(set(result["mapped_assumptions"]), set(REQUIRED_THEOREM_ASSUMPTIONS))
        self.assertTrue(result["non_authorizing"])

    def test_missing_mapping_fails_static_check(self) -> None:
        mapping = load_theorem_assumption_mapping(MAPPING_PATH)
        mapping = copy.deepcopy(mapping)
        mapping["assumption_mappings"] = [
            row for row in mapping["assumption_mappings"] if row["assumption_id"] != "finite_variance"
        ]
        with tempfile.NamedTemporaryFile("w", suffix=".json") as tmp:
            json.dump(mapping, tmp)
            tmp.flush()
            result = verify_theorem_assumption_mapping(
                mapping_path=tmp.name,
                signal_contract_path=SIGNAL_CONTRACT_PATH,
            )
        self.assertEqual(result["status"], "FAIL")
        self.assertIn("missing_mapping_for:finite_variance", result["failures"])

    def test_bad_field_mapping_fails_static_check(self) -> None:
        mapping = load_theorem_assumption_mapping(MAPPING_PATH)
        mapping = copy.deepcopy(mapping)
        mapping["assumption_mappings"][0]["signal_eligibility_field"] = "prose_only"
        with tempfile.NamedTemporaryFile("w", suffix=".json") as tmp:
            json.dump(mapping, tmp)
            tmp.flush()
            result = verify_theorem_assumption_mapping(
                mapping_path=tmp.name,
                signal_contract_path=SIGNAL_CONTRACT_PATH,
            )
        self.assertEqual(result["status"], "FAIL")
        self.assertIn("bad_signal_eligibility_field:bounded_probability_space", result["failures"])


if __name__ == "__main__":
    unittest.main()
