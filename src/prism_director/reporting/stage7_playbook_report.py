from __future__ import annotations

import os
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, List, Optional

import pandas as pd
import subprocess

from src.prism_director.reporting.report_builder import ReportBuildError, _latex_escape


@dataclass
class Stage7PlaybookPaths:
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


def build_stage7_playbook_pdf(*, stage3_run_id: str, repo_root: str) -> Stage7PlaybookPaths:
    run_root = os.path.join(repo_root, "runs", stage3_run_id)
    stage7_dir = os.path.join(run_root, "stage7_research")
    comp_path = os.path.join(stage7_dir, "STRATEGY_COMPARISON_TABLES.csv")

    if not os.path.exists(comp_path):
        raise ReportBuildError("Stage 7 research outputs missing")

    df = pd.read_csv(comp_path)
    rows = []
    for _, r in df.head(10).iterrows():
        rows.append([r.get("strategy"), r.get("n_trades"), r.get("pnl_sum"), r.get("hit_rate"), r.get("used_quotes_any")])

    tbl = _tabular(["strategy", "n_trades", "pnl_sum", "hit_rate", "used_quotes"], rows or [["(none)", "", "", "", ""]])

    notes = "Backtest-only. Profitability over the observed window is evidence, not a guarantee; execution realism is limited."

    tpl_path = os.path.join(repo_root, "src", "prism_director", "reporting", "templates", "stage7_playbook_template.tex")
    tpl = open(tpl_path, "r", encoding="utf-8").read()

    tex = tpl
    tex = tex.replace("<<TIMESTAMP>>", _latex_escape(_utc_now_iso()))
    tex = tex.replace("<<RUN_ID>>", _latex_escape(stage3_run_id))
    tex = tex.replace("<<TABLE_COMP>>", tbl)
    tex = tex.replace("<<NOTES>>", _latex_escape(notes))

    out_dir = os.path.join(run_root, "report_stage7_playbook")
    os.makedirs(out_dir, exist_ok=True)
    tex_path = os.path.join(out_dir, "TRADING_PLAYBOOK.tex")
    pdf_path = os.path.join(out_dir, "TRADING_PLAYBOOK.pdf")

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

    return Stage7PlaybookPaths(report_dir=out_dir, tex_path=tex_path, pdf_path=pdf_path)
