from __future__ import annotations

import json
import os
import subprocess
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

import pandas as pd

from src.prism_director.reporting.report_builder import ReportBuildError, _latex_escape


@dataclass
class Stage4ReportPaths:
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


def build_stage4_report(*, run_id: str, repo_root: str) -> Stage4ReportPaths:
    run_root = os.path.join(repo_root, "runs", run_id)
    stage4_dir = os.path.join(run_root, "stage4")
    live_dir = os.path.join(run_root, "live_kalshi")

    tables_path = os.path.join(stage4_dir, "CALIBRATION_AND_STABILITY_TABLES.csv")
    incidents_path = os.path.join(live_dir, "incidents.jsonl")

    if not os.path.exists(tables_path):
        raise ReportBuildError(f"Missing {tables_path}")

    df = pd.read_csv(tables_path)

    # Small tables
    post_rows = []
    for _, r in df.head(10).iterrows():
        post_rows.append(
            [
                r.get("market_id"),
                f"{r.get('mean_last', '')}",
                f"{r.get('var_last', '')}",
                f"{r.get('n_updates', '')}",
            ]
        )
    tbl_post = _tabular(["market", "mean_last", "var_last", "n_updates"], post_rows or [["(none)", "", "", ""]])

    def _fmt(v: Any) -> str:
        try:
            if v is None:
                return "N/A"
            if isinstance(v, float) and (v != v):
                return "N/A"
            # pandas nan
            import pandas as _pd

            if _pd.isna(v):
                return "N/A"
        except Exception:
            pass
        return str(v)

    lat_rows = []
    if "latency_ms_mean" in df.columns:
        # Prefer rows that actually have latency
        df_lat = df.copy()
        df_lat["latency_ms_mean"] = pd.to_numeric(df_lat["latency_ms_mean"], errors="coerce")
        df_lat = df_lat.dropna(subset=["latency_ms_mean"])
        for _, r in df_lat.sort_values("latency_ms_mean", ascending=True).head(10).iterrows():
            lat_rows.append([r.get("market_id"), _fmt(r.get('latency_ms_mean')), _fmt(r.get('latency_ms_p95'))])
    tbl_lat = _tabular(["market", "lat_mean_ms", "lat_p95_ms"], lat_rows or [["(no latency rows)", "N/A", "N/A"]])

    # Incident breakdown
    counts: Dict[str, int] = {}
    if os.path.exists(incidents_path):
        with open(incidents_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                obj = json.loads(line)
                t = str(obj.get("type", "unknown"))
                counts[t] = counts.get(t, 0) + 1
    inc_rows = [[k, str(v)] for k, v in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))][:20]
    tbl_inc = _tabular(["incident_type", "count"], inc_rows or [["(none)", "0"]])

    # Git commit
    try:
        git_commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=repo_root).decode().strip()
    except Exception:
        git_commit = "UNKNOWN"

    abstract = f"This report summarizes empirical evaluation tables derived from run artifacts for run_id={run_id}."
    conclusion = "These results are preliminary; use them to guide Stage 5 workflow improvement proposals."

    template_path = os.path.join(repo_root, "src", "prism_director", "reporting", "templates", "stage4_template.tex")
    tpl = open(template_path, "r", encoding="utf-8").read()

    tex = tpl
    tex = tex.replace("<<TIMESTAMP>>", _latex_escape(_utc_now_iso()))
    tex = tex.replace("<<RUN_ID>>", _latex_escape(run_id))
    tex = tex.replace("<<GIT_COMMIT>>", _latex_escape(git_commit))
    tex = tex.replace("<<ABSTRACT>>", _latex_escape(abstract))
    tex = tex.replace("<<CONCLUSION>>", _latex_escape(conclusion))
    tex = tex.replace("<<TABLE_POSTERIOR>>", tbl_post)
    tex = tex.replace("<<TABLE_LATENCY>>", tbl_lat)
    tex = tex.replace("<<TABLE_INCIDENTS>>", tbl_inc)

    out_dir = os.path.join(run_root, "report_stage4")
    os.makedirs(out_dir, exist_ok=True)
    tex_path = os.path.join(out_dir, "stage4_report.tex")
    pdf_path = os.path.join(out_dir, "stage4_report.pdf")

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

    return Stage4ReportPaths(report_dir=out_dir, tex_path=tex_path, pdf_path=pdf_path)
