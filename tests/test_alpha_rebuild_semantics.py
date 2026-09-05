from __future__ import annotations

import json
import unittest
from pathlib import Path

from src.prism_director.alpha_rebuild.semantics import semantic_gate


REPO_ROOT = Path(__file__).resolve().parents[1]
BASE = REPO_ROOT / "docs/project-plan/alpha-rebuild"


def _load(name: str) -> dict:
    return json.loads((BASE / name).read_text(encoding="utf-8"))


class TestAlphaRebuildSemantics(unittest.TestCase):
    def test_current_packet_blocks_promotion_honestly(self) -> None:
        result = semantic_gate(
            _load("A2_MODEL_SEMANTICS_SPEC.json"),
            _load("A2_ASSUMPTION_AND_REJECTION_LEDGER.json"),
            _load("A2_SEMANTIC_REVIEW.json"),
        )
        self.assertEqual(result["state"], "BLOCKED_NONINDEPENDENT_REVIEW")
        self.assertEqual(result["promotion_effect"], "NONE")
        self.assertEqual(result["schema_errors"], [])
        self.assertIn("AR10-04", result["blocking_ledger_entries"])

    def test_missing_falsification_metadata_invalidates_packet(self) -> None:
        spec = _load("A2_MODEL_SEMANTICS_SPEC.json")
        ledger = _load("A2_ASSUMPTION_AND_REJECTION_LEDGER.json")
        review = _load("A2_SEMANTIC_REVIEW.json")
        del spec["terms"][0]["falsification_test"]
        result = semantic_gate(spec, ledger, review)
        self.assertEqual(result["state"], "BLOCKED_INVALID_PACKET")
        self.assertIn("term_TERM-STRUCTURAL-SURROGATE_missing:falsification_test", result["schema_errors"])


if __name__ == "__main__":
    unittest.main()
