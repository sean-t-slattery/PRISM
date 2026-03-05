from __future__ import annotations

import json
import os
import tempfile
import unittest
from unittest import mock

from src.prism_director.reporting.report_builder import ReportBuildError, build_apa_report


class TestReportGeneration(unittest.TestCase):
    def _make_synth_run(self) -> str:
        # Create minimal run artifacts structure under a temp runs/<run_id>/live_kalshi.
        root = tempfile.mkdtemp(prefix="prism_report_test_")
        run_id = "TEST_RUN"
        run_dir = os.path.join(root, run_id, "live_kalshi")
        os.makedirs(os.path.join(run_dir, "markets", "M1"), exist_ok=True)

        with open(os.path.join(run_dir, "summary.json"), "w", encoding="utf-8") as f:
            json.dump({"workflow": "LIVE_KALSHI_PRISM_TEST", "run_id": run_id, "git_commit": "abc", "n_markets": 1, "config_snapshot": {}}, f)

        with open(os.path.join(run_dir, "metrics_aggregated.csv"), "w", encoding="utf-8") as f:
            f.write("run_id,market_id,t,latency_ms,data_quality_flags,score_proxy\n")
            f.write("TEST_RUN,M1,0,1,[],0.5\n")

        with open(os.path.join(run_dir, "incidents.jsonl"), "w", encoding="utf-8") as f:
            f.write(json.dumps({"type": "none"}) + "\n")

        with open(os.path.join(run_dir, "markets", "M1", "posterior_timeseries.csv"), "w", encoding="utf-8") as f:
            f.write("t,alpha,beta,mean,var\n")
            f.write("0,1,1,0.5,0.1\n")

        with open(os.path.join(run_dir, "markets", "M1", "diagnostics.json"), "w", encoding="utf-8") as f:
            json.dump({"ok": True}, f)

        return run_dir

    def test_build_writes_tex_even_without_pdflatex(self) -> None:
        run_dir = self._make_synth_run()
        template = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src", "prism_director", "reporting", "apa_template.tex"))

        # Force no pdflatex.
        with mock.patch.dict(os.environ, {"PATH": ""}):
            with self.assertRaises(ReportBuildError):
                build_apa_report(run_dir=run_dir, template_path=template)

            report_dir = os.path.join(os.path.dirname(run_dir), "report")
            self.assertTrue(os.path.exists(os.path.join(report_dir, "run_report.tex")))

    def test_email_sender_attaches_pdf(self) -> None:
        from src.prism_director.reporting.email_sender import send_report_email

        # Create a dummy pdf file.
        tmp = tempfile.mkdtemp(prefix="prism_email_test_")
        pdf = os.path.join(tmp, "r.pdf")
        with open(pdf, "wb") as f:
            f.write(b"%PDF-1.4\n")

        with mock.patch.dict(
            os.environ,
            {
                "PRISM_EMAIL_ENABLED": "1",
                "SMTP_HOST": "smtp.example.com",
                "SMTP_PORT": "587",
                "SMTP_TO": "to@example.com",
                "SMTP_USER": "user@example.com",
                "SMTP_PASSWORD": "pw",
            },
        ):
            with mock.patch("smtplib.SMTP") as smtp_cls:
                send_report_email(run_id="R1", pdf_path=pdf, markets_tested=1, events_processed=2)
                self.assertTrue(smtp_cls.called)


if __name__ == "__main__":
    unittest.main()
