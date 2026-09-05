from __future__ import annotations

import subprocess
import unittest
from pathlib import Path
from unittest import mock

from scripts.alpha_rebuild.audit_write_surface import audit_repo
from src.prism_director.alpha_rebuild.write_boundary import LegacyWriteSurfaceRetired
from src.prism_kalshi_live.connectors.kalshi_rest import KalshiRestClient


REPO_ROOT = Path(__file__).resolve().parents[1]


class TestAlphaRebuildWriteBoundary(unittest.TestCase):
    def test_static_call_graph_audit_passes(self) -> None:
        report = audit_repo()
        self.assertEqual(report["summary"]["status"], "PASS", report["findings"])
        self.assertEqual(report["summary"]["failure_count"], 0)
        self.assertTrue(report["mutation_definitions"])
        self.assertTrue(all(item["retired_stub"] for item in report["mutation_definitions"]))

    def test_connector_mutations_fail_without_opening_http(self) -> None:
        client = KalshiRestClient(base_url="https://example.invalid", max_retries=0, use_auth=False)
        with mock.patch("urllib.request.urlopen") as open_url:
            with self.assertRaises(LegacyWriteSurfaceRetired):
                client.create_order({"decision_artifact_id": "not-an-authorization"})
            with self.assertRaises(LegacyWriteSurfaceRetired):
                client.cancel_order("order-1")
            with self.assertRaises(LegacyWriteSurfaceRetired):
                client.decrease_order("order-1", {"reduce_by": 1})
        open_url.assert_not_called()

    def test_retired_launchers_exit_before_argument_parsing_or_network_setup(self) -> None:
        report = audit_repo()
        for rel_path in report["retired_entrypoints"]:
            proc = subprocess.run(
                ["python3", rel_path],
                cwd=REPO_ROOT,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 3, f"{rel_path}: {proc.stdout}\n{proc.stderr}")
            self.assertIn("RETIRED_ALPHA_REBUILD_READ_ONLY", proc.stdout)


if __name__ == "__main__":
    unittest.main()
