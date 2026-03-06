from __future__ import annotations

import json
import os
import subprocess
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Dict, List, Mapping, Optional

from src.prism_director.reporting.report_builder import ReportBuildError, _latex_escape  # reuse escape


@dataclass
class DiscoveryReportPaths:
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


def build_market_discovery_report(*, run_root: str, template_path: str, repo_root: str) -> DiscoveryReportPaths:
    """Build a PDF report for runs/<run_id>/market_discovery.

    run_root: runs/<run_id>
    writes to runs/<run_id>/report_stage2/
    """

    md_dir = os.path.join(run_root, "market_discovery")
    selected_path = os.path.join(md_dir, "selected_markets.json")
    scores_path = os.path.join(md_dir, "market_scores.csv")
    report_md_path = os.path.join(md_dir, "DISCOVERY_REPORT.md")

    if not os.path.exists(selected_path):
        raise ReportBuildError(f"Missing selected_markets.json at {selected_path}")

    sel = json.load(open(selected_path, "r", encoding="utf-8"))
    run_id = str(sel.get("run_id") or os.path.basename(run_root))

    # Git commit
    try:
        git_commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=repo_root).decode().strip()
    except Exception:
        git_commit = "UNKNOWN"

    # Top 10 overall table
    top_ids = sel.get("selected_market_ids", [])
    top10_rows = []
    for i, mid in enumerate(top_ids, start=1):
        top10_rows.append([str(i), str(mid)])

    top10_table = _tabular(["rank", "market_id"], top10_rows or [["-", "(none)"]])

    # Per-category diagnostic table
    percat = sel.get("selected_per_category_ids", {}) or {}
    percat_rows = []
    for cat, mids in list(percat.items())[:25]:
        percat_rows.append([str(cat), ",".join([str(x) for x in mids[:10]])])
    percat_table = _tabular(["category", "market_ids"], percat_rows or [["(none)", ""]])

    # Thresholds summary: derive from filtered_markets.json if present
    filtered_path = os.path.join(md_dir, "filtered_markets.json")
    used_thr = "(unknown)"
    if os.path.exists(filtered_path):
        fobj = json.load(open(filtered_path, "r", encoding="utf-8"))
        if isinstance(fobj, dict) and "used_volume_threshold" in fobj:
            used_thr = str(fobj.get("used_volume_threshold"))

    thresholds_table = _tabular(
        ["key", "value"],
        [
            ["selection_policy", json.dumps(sel.get("selection_policy"))],
            ["used_volume_threshold", used_thr],
            ["top_overall_count", str(len(top_ids))],
            ["per_category_buckets", str(len(percat))],
        ],
    )

    summary_text = (
        f"This report summarizes the Stage 2 Kalshi market discovery run. "
        f"Selected overall markets: {len(top_ids)}. "
        f"Per-category buckets: {len(percat)}."
    )

    with open(template_path, "r", encoding="utf-8") as f:
        tpl = f.read()

    tex = tpl
    tex = tex.replace("<<TIMESTAMP>>", _latex_escape(_utc_now_iso()))
    tex = tex.replace("<<RUN_ID>>", _latex_escape(run_id))
    tex = tex.replace("<<GIT_COMMIT>>", _latex_escape(git_commit))
    tex = tex.replace("<<SUMMARY_TEXT>>", _latex_escape(summary_text))
    tex = tex.replace("<<THRESHOLDS_TABLE>>", thresholds_table)
    tex = tex.replace("<<TOP10_TABLE>>", top10_table)
    tex = tex.replace("<<PERCAT_TABLE>>", percat_table)

    out_dir = os.path.join(run_root, "report_stage2")
    os.makedirs(out_dir, exist_ok=True)
    tex_path = os.path.join(out_dir, "stage2_market_discovery_report.tex")
    pdf_path = os.path.join(out_dir, "stage2_market_discovery_report.pdf")

    with open(tex_path, "w", encoding="utf-8") as f:
        f.write(tex)

    pdflatex = _which("pdflatex")
    if not pdflatex:
        raise ReportBuildError("pdflatex not found on PATH")

    # Compile twice
    for _ in range(2):
        subprocess.run(
            [pdflatex, "-interaction=nonstopmode", "-halt-on-error", os.path.basename(tex_path)],
            cwd=out_dir,
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

    produced = os.path.join(out_dir, "stage2_market_discovery_report.pdf")
    # pdflatex will output .pdf named after tex file
    out_pdf = os.path.join(out_dir, "stage2_market_discovery_report.pdf")
    generated = os.path.join(out_dir, "stage2_market_discovery_report.pdf")
    # rename from tex basename
    gen = os.path.join(out_dir, os.path.splitext(os.path.basename(tex_path))[0] + ".pdf")
    if os.path.exists(gen) and gen != pdf_path:
        os.replace(gen, pdf_path)

    return DiscoveryReportPaths(report_dir=out_dir, tex_path=tex_path, pdf_path=pdf_path)
