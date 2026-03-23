from __future__ import annotations

import os
import re
import unittest


REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


class TestPrismExecutionBypassAudit(unittest.TestCase):
    def test_only_prism_validation_runner_calls_create_order(self) -> None:
        allowed = {
            os.path.join(REPO_ROOT, "scripts", "run_prism_driven_demo_validation.py"),
            os.path.join(REPO_ROOT, "tests", "test_kalshi_live_connector.py"),
        }
        offenders = []
        skip_dirs = {".git", ".strategy-pop-wt", ".sort-wt", ".pnl-audit-wt", ".committer-unblock-wt", ".hotfix-wt", ".deploy-main-wt", "archive"}
        for root, dirs, files in os.walk(REPO_ROOT):
            parts = set(root.split(os.sep))
            if parts & skip_dirs:
                continue
            dirs[:] = [d for d in dirs if d not in skip_dirs]
            for fn in files:
                if not fn.endswith(".py"):
                    continue
                path = os.path.join(root, fn)
                with open(path, "r", encoding="utf-8", errors="ignore") as f:
                    txt = f.read()
                if re.search(r"\bcreate_order\s*\(", txt):
                    if path not in allowed and not path.endswith(os.path.join("src", "prism_kalshi_live", "connectors", "kalshi_rest.py")):
                        offenders.append(path)
        self.assertEqual(offenders, [], msg=f"Unexpected create_order call sites: {offenders}")


if __name__ == "__main__":
    unittest.main()
