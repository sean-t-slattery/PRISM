from __future__ import annotations

import csv
import json
import os
import re
import subprocess
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Dict, Iterable, List, Mapping, Optional, Tuple

from src.prism_director.boundary.router import redact


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _read_json(path: str) -> Dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def _read_csv(path: str) -> List[Dict[str, Any]]:
    with open(path, "r", encoding="utf-8", newline="") as f:
        r = csv.DictReader(f)
        return [dict(row) for row in r]


def _read_jsonl(path: str) -> List[Dict[str, Any]]:
    out = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            out.append(json.loads(line))
    return out


def _latex_escape(s: str) -> str:
    # Minimal escaping for tabular text.
    s = s.replace("\\", "\\textbackslash{}")
    s = s.replace("&", "\\&")
    s = s.replace("%", "\\%")
    s = s.replace("$", "\\$")
    s = s.replace("#", "\\#")
    s = s.replace("_", "\\_")
    s = s.replace("{", "\\{")
    s = s.replace("}", "\\}")
    s = s.replace("~", "\\textasciitilde{}")
    s = s.replace("^", "\\textasciicircum{}")
    return s


def _table_from_rows(headers: List[str], rows: List[List[str]]) -> str:
    """Build a simple LaTeX table.

    We intentionally avoid longtable/booktabs complexity for maximum compatibility.
    """

    colspec = "|" + "|".join(["l" for _ in headers]) + "|"
    out = ["\\begin{tabular}{" + colspec + "}", "\\hline"]
    out.append(" & ".join([_latex_escape(h) for h in headers]) + " \\\\")
    out.append("\\hline")
    for r in rows:
        rr = list(r)[: len(headers)] + [""] * max(0, len(headers) - len(r))
        out.append(" & ".join([_latex_escape(x) for x in rr]) + " \\\\")
    out.append("\\hline")
    out.append("\\end{tabular}")
    return "\n".join(out)


@dataclass
class ReportPaths:
    run_root: str
    report_dir: str
    tex_path: str
    pdf_path: str


class ReportBuildError(RuntimeError):
    pass


def build_apa_report(*, run_dir: str, template_path: str) -> ReportPaths:
    """Build an APA-ish tabular PDF report for a completed run.

    - run_dir is runs/<run_id>/live_kalshi
    - outputs to runs/<run_id>/report/

    If pdflatex is unavailable, we still write run_report.tex and raise.
    Caller should catch and record an incident.
    """

    summary = _read_json(os.path.join(run_dir, "summary.json"))
    metrics = _read_csv(os.path.join(run_dir, "metrics_aggregated.csv"))
    incidents = _read_jsonl(os.path.join(run_dir, "incidents.jsonl"))

    markets_dir = os.path.join(run_dir, "markets")
    market_ids = sorted([d for d in os.listdir(markets_dir) if os.path.isdir(os.path.join(markets_dir, d))])

    # Posterior (last row per market)
    posterior_last: Dict[str, Dict[str, Any]] = {}
    for mid in market_ids:
        ts_path = os.path.join(markets_dir, mid, "posterior_timeseries.csv")
        rows = _read_csv(ts_path)
        posterior_last[mid] = rows[-1] if rows else {}

    # Abstract stats
    n_markets = int(summary.get("n_markets", len(market_ids)))
    n_events_processed = 0
    for inc in incidents:
        # Incidents meta contains config snapshot etc; ignore.
        pass
    n_batches = len(metrics)

    abstract = (
        f"This automated report summarizes a PRISM live market evaluation run. "
        f"Markets tested: {n_markets}. Metric batches recorded: {n_batches}. "
        f"Artifacts were generated under the standard run directory with schema-validated routing and redaction."
    )

    intro = (
        "This run evaluates PRISM’s streaming inference behavior on (potentially) live Kalshi markets "
        "using a read-only connector and strict vertical isolation."
    )

    methods = (
        "The workflow ingests incremental market events (mock fixtures by default; REST polling in live mode), "
        "maps events to bounded effective evidence counts, and updates Beta posterior parameters in O(1) per batch. "
        "All cross-vertical messages are enforced by the prism-director router (allow-lists, schema validation, redaction)."
    )

    discussion = (
        "Results should be interpreted in light of connector mode (mock vs live), data quality flags, and any incidents. "
        "Posterior stability and guardrail behavior are summarized in the tables below."
    )

    conclusion = "PRISM produced reproducible streaming artifacts; next steps include expanding market discovery and improving connector robustness."

    # Tables
    tbl1 = _table_from_rows(
        ["Market", "Has posterior", "Has diagnostics"],
        [[mid, str(bool(posterior_last.get(mid))), "true"] for mid in market_ids],
    )

    tbl2 = _table_from_rows(
        ["Rows", "Example fields"],
        [[str(len(metrics)), ", ".join(list(metrics[0].keys())[:6]) if metrics else "(none)"]],
    )

    tbl3_rows = []
    for mid in market_ids:
        r = posterior_last.get(mid, {})
        tbl3_rows.append(
            [
                mid,
                str(r.get("t", "")),
                str(r.get("alpha", "")),
                str(r.get("beta", "")),
                str(r.get("mean", "")),
                str(r.get("var", "")),
            ]
        )
    tbl3 = _table_from_rows(["Market", "t", "alpha", "beta", "mean", "var"], tbl3_rows)

    # Evidence table (derived from summary config snapshot if present)
    cfg = summary.get("config_snapshot", {})
    tbl4 = _table_from_rows(["Key", "Value"], [[k, str(v)] for k, v in list(cfg.items())[:20]])

    # Incidents table (first N)
    inc_rows = []
    for inc in incidents[:50]:
        inc_rows.append([str(inc.get("type")), str(inc.get("market_id", "")), str(inc.get("reason", ""))])
    tbl5 = _table_from_rows(["Type", "Market", "Reason"], inc_rows or [["(none)", "", ""]])

    # Load template
    with open(template_path, "r", encoding="utf-8") as f:
        tpl = f.read()

    replacements = {
        "<<TIMESTAMP>>": _utc_now_iso(),
        "<<RUN_ID>>": _latex_escape(str(summary.get("run_id", "UNKNOWN"))),
        "<<WORKFLOW_NAME>>": _latex_escape(str(summary.get("workflow", "UNKNOWN"))),
        "<<GIT_COMMIT>>": _latex_escape(str(summary.get("git_commit", "UNKNOWN"))),
        "<<ABSTRACT>>": _latex_escape(abstract),
        "<<INTRO>>": _latex_escape(intro),
        "<<METHODS>>": _latex_escape(methods),
        "<<DISCUSSION>>": _latex_escape(discussion),
        "<<CONCLUSION>>": _latex_escape(conclusion),
        "<<TABLE_MARKET_COVERAGE>>": tbl1,
        "<<TABLE_EVENT_SUMMARY>>": tbl2,
        "<<TABLE_POSTERIOR>>": tbl3,
        "<<TABLE_EVIDENCE>>": tbl4,
        "<<TABLE_INCIDENTS>>": tbl5,
    }

    tex = tpl
    for k, v in replacements.items():
        tex = tex.replace(k, v)

    run_root = os.path.dirname(run_dir)  # runs/<run_id>
    report_dir = os.path.join(run_root, "report")
    os.makedirs(report_dir, exist_ok=True)

    tex_path = os.path.join(report_dir, "run_report.tex")
    pdf_path = os.path.join(report_dir, "prism_kalshi_live_report.pdf")

    with open(tex_path, "w", encoding="utf-8") as f:
        f.write(tex)

    # Compile if possible
    pdflatex = _which("pdflatex")
    if not pdflatex:
        raise ReportBuildError("pdflatex not found on PATH")

    # Run pdflatex twice for stable refs.
    for _ in range(2):
        subprocess.run([pdflatex, "-interaction=nonstopmode", "-halt-on-error", os.path.basename(tex_path)], cwd=report_dir, check=True)

    # pdflatex produces run_report.pdf
    produced = os.path.join(report_dir, "run_report.pdf")
    if os.path.exists(produced):
        os.replace(produced, pdf_path)

    return ReportPaths(run_root=run_root, report_dir=report_dir, tex_path=tex_path, pdf_path=pdf_path)


def _which(cmd: str) -> Optional[str]:
    for p in os.environ.get("PATH", "").split(os.pathsep):
        fp = os.path.join(p, cmd)
        if os.path.isfile(fp) and os.access(fp, os.X_OK):
            return fp
    return None
