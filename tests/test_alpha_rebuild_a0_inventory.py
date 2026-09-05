from __future__ import annotations

import unittest
from pathlib import Path

from scripts.alpha_rebuild.build_a0_inventory import build_inventory


REPO_ROOT = Path(__file__).resolve().parents[1]


class TestA0Inventory(unittest.TestCase):
    def test_inventory_classifies_every_matching_historical_run(self) -> None:
        inventory = build_inventory(REPO_ROOT)
        expected = [
            item
            for item in (REPO_ROOT / "runs").iterdir()
            if item.is_dir() and item.name.startswith(("kalshi-demo", "kalshi-prod", "prism-overhaul-real-demo"))
        ]
        self.assertEqual(inventory["historical_run_count"], len(expected))
        self.assertTrue(inventory["historical_runs"])
        self.assertTrue(
            all(item["disposition"] == "HISTORICAL_ONLY_NO_ALPHA_OR_READINESS_CLAIM" for item in inventory["historical_runs"])
        )
        self.assertIn("PRISM_REQUIRE_DECISION_ARTIFACT", inventory["retired_environment_switches"])


if __name__ == "__main__":
    unittest.main()
