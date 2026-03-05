from __future__ import annotations

import ast
import json
import os
import subprocess
import tempfile
import unittest


REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


class TestKalshiRefsBootstrap(unittest.TestCase):
    def test_bootstrap_offline_pins_lockfile(self) -> None:
        # Run in a temp copy-like structure by pointing working dir at repo root
        # and letting the script create external/kalshi_org/* locally.
        script = os.path.join(REPO_ROOT, "scripts", "bootstrap_kalshi_refs.sh")
        self.assertTrue(os.path.exists(script))

        # Ensure it doesn't require credentials and can run without network.
        subprocess.check_call([script, "--offline", "--pin"], cwd=REPO_ROOT)

        lockfile = os.path.join(REPO_ROOT, "external", "kalshi_org", "KALSHI_REFS.lock")
        self.assertTrue(os.path.exists(lockfile))

        # Verify there is at least one JSONL entry.
        entries = []
        with open(lockfile, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                entries.append(json.loads(line))
        self.assertGreaterEqual(len(entries), 1)
        self.assertIn("repo", entries[0])
        self.assertIn("sha", entries[0])


class TestPrismKalshiLiveIsolation(unittest.TestCase):
    def test_no_import_from_prism_research(self) -> None:
        base = os.path.join(REPO_ROOT, "src", "prism_kalshi_live")
        self.assertTrue(os.path.isdir(base))

        bad = []
        for root, _, files in os.walk(base):
            for fn in files:
                if not fn.endswith(".py"):
                    continue
                path = os.path.join(root, fn)
                with open(path, "r", encoding="utf-8") as f:
                    tree = ast.parse(f.read(), filename=path)
                for node in ast.walk(tree):
                    if isinstance(node, ast.Import):
                        for alias in node.names:
                            # Reject ONLY PRISM-research imports (allow stdlib and other project modules).
                            if alias.name.startswith("src.prism_research"):
                                bad.append((path, alias.name))
                    if isinstance(node, ast.ImportFrom) and node.module:
                        mod = node.module
                        # Reject ONLY PRISM-research imports.
                        if mod.startswith("src.prism_research"):
                            bad.append((path, mod))

        self.assertEqual(
            bad,
            [],
            msg=f"PRISM-kalshi-live module illegally imports PRISM-research: {bad}",
        )


class TestMockWorkflowRuns(unittest.TestCase):
    def test_cli_mock_consumes_fixtures_and_writes_artifacts(self) -> None:
        script = os.path.join(REPO_ROOT, "scripts", "run_live_kalshi_prism_test.py")
        out_root = tempfile.mkdtemp(prefix="prism_live_kalshi_runs_")
        subprocess.check_call(
            [
                "python3",
                script,
                "--markets",
                "DEMO1,DEMO2",
                "--max-batches",
                "10",
                "--batch-size",
                "1",
                "--mock",
                "--out-root",
                out_root,
            ],
            cwd=REPO_ROOT,
        )

        # Find the created run directory (one level down).
        runs = os.listdir(out_root)
        self.assertGreaterEqual(len(runs), 1)
        run_id = sorted(runs)[-1]
        base = os.path.join(out_root, run_id, "live_kalshi")
        self.assertTrue(os.path.exists(os.path.join(base, "summary.json")))
        self.assertTrue(os.path.exists(os.path.join(base, "metrics_aggregated.csv")))
        self.assertTrue(os.path.exists(os.path.join(base, "incidents.jsonl")))
        self.assertTrue(os.path.exists(os.path.join(base, "markets", "DEMO1", "posterior_timeseries.csv")))


if __name__ == "__main__":
    unittest.main()
