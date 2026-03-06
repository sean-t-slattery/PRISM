from __future__ import annotations

import os
import tempfile
import unittest

from src.prism_director.eval_stage4.postmortem import Stage4Config, build_stage4_artifacts


class TestStage4Eval(unittest.TestCase):
    def test_stage4_builds_from_existing_stage3(self) -> None:
        # This test is light-touch: it only checks that stage4 artifacts can be built
        # from the known Stage3 run if present. If absent, it skips.
        run_id = os.environ.get("PRISM_TEST_STAGE3_RUN_ID", "STAGE3_20260306T034947Z")
        if not os.path.exists(os.path.join("runs", run_id, "live_kalshi", "summary.json")):
            self.skipTest("stage3 run artifacts not present")

        out_dir = build_stage4_artifacts(Stage4Config(run_id=run_id))
        self.assertTrue(os.path.exists(os.path.join(out_dir, "POSTMORTEM_ANALYSIS.md")))
        self.assertTrue(os.path.exists(os.path.join(out_dir, "CALIBRATION_AND_STABILITY_TABLES.csv")))
        self.assertTrue(os.path.exists(os.path.join(out_dir, "WORKFLOW_IMPROVEMENT_PROPOSALS.json")))


if __name__ == "__main__":
    unittest.main()
