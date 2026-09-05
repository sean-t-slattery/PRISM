from __future__ import annotations

import unittest

from scripts.alpha_rebuild.audit_write_surface import audit_repo

class TestPrismExecutionBypassAudit(unittest.TestCase):
    def test_static_call_graph_audit_replaces_regex_only_bypass_check(self) -> None:
        report = audit_repo()
        self.assertEqual(report["summary"]["status"], "PASS", report["findings"])
        self.assertEqual(report["summary"]["failure_count"], 0)
        self.assertTrue(all(item["retired_stub"] for item in report["mutation_definitions"]))


if __name__ == "__main__":
    unittest.main()
