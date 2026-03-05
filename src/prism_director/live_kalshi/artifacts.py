from __future__ import annotations

import csv
import json
import os
import subprocess
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Dict, Iterable, List, Mapping, Optional

from src.prism_director.boundary.router import redact
from src.prism_director.boundary.schemas import SCHEMA_VERSIONS


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _git_commit_hash(repo_root: str) -> str:
    try:
        out = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=repo_root)
        return out.decode("utf-8").strip()
    except Exception:
        return "UNKNOWN"


@dataclass
class RunArtifactWriter:
    repo_root: str

    def write_run_artifacts(
        self,
        *,
        run_id: str,
        workflow_name: str,
        config_snapshot: Mapping[str, Any],
        per_market_posterior_rows: Mapping[str, List[Mapping[str, Any]]],
        per_market_diagnostics: Mapping[str, Mapping[str, Any]],
        metrics_rows: List[Mapping[str, Any]],
        incidents: List[Mapping[str, Any]],
        out_root: str = "runs",
    ) -> str:
        """Write run artifacts under runs/<run_id>/live_kalshi/...

        Returns the output directory for the workflow.
        """

        base = os.path.join(out_root, run_id, "live_kalshi")
        markets_dir = os.path.join(base, "markets")
        os.makedirs(markets_dir, exist_ok=True)

        meta = {
            "workflow": workflow_name,
            "run_id": run_id,
            "git_commit": _git_commit_hash(self.repo_root),
            "created_at": _utc_now_iso(),
            "schema_versions": dict(SCHEMA_VERSIONS),
            "config_snapshot": redact(dict(config_snapshot)),
        }

        # summary.json
        summary_path = os.path.join(base, "summary.json")
        with open(summary_path, "w", encoding="utf-8") as f:
            json.dump(
                {
                    **meta,
                    "n_markets": len(per_market_posterior_rows),
                    "markets": sorted(per_market_posterior_rows.keys()),
                },
                f,
                indent=2,
            )

        # per-market
        for market_id, rows in per_market_posterior_rows.items():
            mdir = os.path.join(markets_dir, market_id)
            os.makedirs(mdir, exist_ok=True)
            ts_path = os.path.join(mdir, "posterior_timeseries.csv")
            if rows:
                fieldnames = sorted({k for r in rows for k in r.keys()})
            else:
                fieldnames = ["t", "alpha", "beta", "mean", "var"]
            with open(ts_path, "w", encoding="utf-8", newline="") as f:
                w = csv.DictWriter(f, fieldnames=fieldnames)
                w.writeheader()
                for r in rows:
                    w.writerow(dict(r))

            diag_path = os.path.join(mdir, "diagnostics.json")
            with open(diag_path, "w", encoding="utf-8") as f:
                diag_obj = {**meta, "market_id": market_id, **redact(dict(per_market_diagnostics.get(market_id, {})))}
                json.dump(diag_obj, f, indent=2)

        # metrics_aggregated.csv
        metrics_path = os.path.join(base, "metrics_aggregated.csv")
        if metrics_rows:
            fieldnames = sorted({k for r in metrics_rows for k in r.keys()})
        else:
            fieldnames = ["market_id", "t", "latency_ms", "score_proxy"]
        with open(metrics_path, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=fieldnames)
            w.writeheader()
            for r in metrics_rows:
                w.writerow(dict(r))

        # incidents.jsonl
        incidents_path = os.path.join(base, "incidents.jsonl")
        with open(incidents_path, "w", encoding="utf-8") as f:
            for inc in incidents:
                f.write(json.dumps({**meta, **redact(dict(inc))}, sort_keys=True) + "\n")

        return base
