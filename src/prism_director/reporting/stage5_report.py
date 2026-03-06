from __future__ import annotations

import json
import os
import subprocess
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from src.prism_director.reporting.report_builder import ReportBuildError, _latex_escape


@dataclass
class Stage5ReportPaths:
    report_dir: str
    tex_path: str
    pdf_path: str


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _which(cmd: str) -> Optional[str]:
    for p in os.environ.get("PATH", "").split(os.pathsep):
        fp = os.path.join(p, cmd)
        if os.path.isfile(fp) and os.access(fp, os.X_OK):
            return fp
    return None


def _tabular(headers: List[str], rows: List[List[str]]) -> str:
    colspec = "|" + "|".join(["l" for _ in headers]) + "|"
    out = ["\\begin{tabular}{" + colspec + "}", "\\hline"]
    out.append(" & ".join([_latex_escape(h) for h in headers]) + " \\\\")
    out.append("\\hline")
    for r in rows:
        rr = list(r)[: len(headers)] + [""] * max(0, len(headers) - len(r))
        out.append(" & ".join([_latex_escape(str(x)) for x in rr]) + " \\\\")
    out.append("\\hline")
    out.append("\\end{tabular}")
    return "\n".join(out)


def build_stage5_report(*, run_id: str, repo_root: str) -> Stage5ReportPaths:
    run_root = os.path.join(repo_root, "runs", run_id)
    stage4_proposals = os.path.join(run_root, "stage4", "WORKFLOW_IMPROVEMENT_PROPOSALS.json")
    proposals = {"proposals": []}
    if os.path.exists(stage4_proposals):
        proposals = json.load(open(stage4_proposals, "r", encoding="utf-8"))

    rows = []
    for p in proposals.get("proposals", [])[:25]:
        rows.append([p.get("id"), p.get("risk"), p.get("title")])

    tbl = _tabular(["proposal_id", "risk", "title"], rows or [["(none)", "", ""]])

    summary = f"Stage 5 summarizes the current proposal set derived from Stage 4 for run_id={run_id}."

    tpl_path = os.path.join(repo_root, "src", "prism_director", "reporting", "templates", "stage5_template.tex")
    tpl = open(tpl_path, "r", encoding="utf-8").read()

    tex = tpl
    tex = tex.replace("<<TIMESTAMP>>", _latex_escape(_utc_now_iso()))
    tex = tex.replace("<<RUN_ID>>", _latex_escape(run_id))
    tex = tex.replace("<<SUMMARY>>", _latex_escape(summary))
    tex = tex.replace("<<TABLE_PROPOSALS>>", tbl)

    out_dir = os.path.join(run_root, "report_stage5")
    os.makedirs(out_dir, exist_ok=True)
    tex_path = os.path.join(out_dir, "stage5_report.tex")
    pdf_path = os.path.join(out_dir, "stage5_report.pdf")

    with open(tex_path, "w", encoding="utf-8") as f:
        f.write(tex)

    pdflatex = _which("pdflatex")
    if not pdflatex:
        raise ReportBuildError("pdflatex not found")

    for _ in range(2):
        subprocess.run([pdflatex, "-interaction=nonstopmode", "-halt-on-error", os.path.basename(tex_path)], cwd=out_dir, check=True)

    gen = os.path.join(out_dir, os.path.splitext(os.path.basename(tex_path))[0] + ".pdf")
    if os.path.exists(gen) and gen != pdf_path:
        os.replace(gen, pdf_path)

    return Stage5ReportPaths(report_dir=out_dir, tex_path=tex_path, pdf_path=pdf_path)
