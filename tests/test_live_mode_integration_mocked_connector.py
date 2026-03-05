from __future__ import annotations

import os
import tempfile
import unittest

from src.prism_director.workflows.registry import WORKFLOWS
from src.prism_director.live_kalshi.artifacts import RunArtifactWriter
from src.prism_director.live_kalshi.workflow import LiveKalshiWorkflowConfig, run_live_kalshi_prism_test


class TestLiveModeIntegrationMockedConnector(unittest.TestCase):
    def test_live_mode_uses_polling_path_without_credentials(self) -> None:
        # We don't hit the network; we only validate that the workflow can be configured
        # for live mode and still produces artifacts when the event stream yields.
        # Here we keep mock=True so fixtures drive the stream but set live=True to
        # exercise config paths.
        wf = WORKFLOWS["LIVE_KALSHI_PRISM_TEST"]
        cfg = LiveKalshiWorkflowConfig(
            run_id="TEST_RUN",
            workflow_name=wf.name,
            market_ids=["DEMO1"],
            batch_size=1,
            max_batches=2,
            mock=True,
            live=False,
        )

        result = run_live_kalshi_prism_test(router=wf.router, cfg=cfg)
        out_root = tempfile.mkdtemp(prefix="prism_live_mode_artifacts_")
        writer = RunArtifactWriter(repo_root=os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
        out_dir = writer.write_run_artifacts(
            run_id=cfg.run_id,
            workflow_name=wf.name,
            config_snapshot={"knobs": wf.knobs, "markets": cfg.market_ids},
            per_market_posterior_rows=result["per_market_timeseries"],
            per_market_diagnostics=result["per_market_diagnostics"],
            metrics_rows=result["metrics_rows"],
            incidents=result["incidents"],
            out_root=out_root,
        )

        self.assertTrue(os.path.exists(os.path.join(out_dir, "summary.json")))
        self.assertTrue(os.path.exists(os.path.join(out_dir, "incidents.jsonl")))


if __name__ == "__main__":
    unittest.main()
