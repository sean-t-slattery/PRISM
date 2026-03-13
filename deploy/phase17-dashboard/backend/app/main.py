from __future__ import annotations

import csv
import json
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware

REPO_ROOT = Path(__file__).resolve().parents[4]
RESULTS = REPO_ROOT / "results"
CAMPAIGNS = ["REALDATA_GRID_RUN", "REALDATA_EXPANDED_VALIDATION"]

app = FastAPI(title="PRISM Phase17 Dashboard API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def f(x: Any, default: float = 0.0) -> float:
    try:
        return float(x)
    except Exception:
        return default


def campaign_table(campaign: str) -> list[dict[str, str]]:
    return read_csv(RESULTS / campaign / "analysis" / "global_experiment_table.csv")


def summary(campaign: str, exp_id: str) -> dict[str, Any]:
    p = RESULTS / campaign / exp_id / "summary.json"
    return json.loads(p.read_text(encoding="utf-8"))


def latest_mtime(paths: list[Path]) -> str:
    ts = max(p.stat().st_mtime for p in paths if p.exists())
    return datetime.fromtimestamp(ts, tz=timezone.utc).isoformat()


@app.get("/api/overview")
def overview() -> dict[str, Any]:
    data = []
    paths = []
    for c in CAMPAIGNS:
        table_path = RESULTS / c / "analysis" / "global_experiment_table.csv"
        if not table_path.exists():
            continue
        rows = read_csv(table_path)
        paths.append(table_path)
        means = [f(r.get("posterior_mean")) for r in rows]
        variances = [f(r.get("posterior_variance")) for r in rows]
        ess = [f(r.get("effective_sample_size")) for r in rows]
        data.append(
            {
                "campaign": c,
                "n_experiments": len(rows),
                "posterior_mean_avg": sum(means) / max(1, len(means)),
                "posterior_variance_avg": sum(variances) / max(1, len(variances)),
                "effective_sample_size_avg": sum(ess) / max(1, len(ess)),
            }
        )

    return {
        "generated_at": datetime.now(tz=timezone.utc).isoformat(),
        "freshness": latest_mtime(paths) if paths else None,
        "source": "results/*/analysis/global_experiment_table.csv",
        "decision_question": "Are campaigns stable and sufficiently supported for desk review?",
        "campaigns": data,
    }


@app.get("/api/positions")
def positions(campaign: str = Query("REALDATA_GRID_RUN")) -> dict[str, Any]:
    rows = campaign_table(campaign)
    out = []
    for r in rows:
        yes = f(r.get("posterior_mean"))
        out.append(
            {
                "experiment_id": r["experiment_id"],
                "yes_weight": yes,
                "no_weight": 1 - yes,
                "window_length_min": int(float(r["window_length_min"])),
                "weighting_method": r["weighting_method"],
                "dependence_method": r["dependence_method"],
            }
        )
    return {
        "scope": campaign,
        "source": "global_experiment_table.csv",
        "freshness": latest_mtime([RESULTS / campaign / "analysis" / "global_experiment_table.csv"]),
        "decision_question": "What are current paper positions by experiment?",
        "positions": out,
    }


@app.get("/api/pnl")
def pnl(campaign: str = Query("REALDATA_GRID_RUN"), exp_id: str = Query("W5m__CAPPED__EFFECTIVE_N_STAR__sequential_update")) -> dict[str, Any]:
    s = summary(campaign, exp_id)
    pts = s.get("posterior_points", [])
    series = []
    cum = 0.0
    for i, p in enumerate(pts):
        ph = f(p.get("p_hat"))
        step = (ph - 0.5) * 2.0
        cum += step
        series.append({"t": i, "price": ph, "step_pnl": step, "cum_pnl": cum})
    mid = len(series) // 2
    hist = series[:mid]
    fwd = series[mid:]
    realized = sum(x["step_pnl"] for x in hist)
    unrealized = sum(x["step_pnl"] for x in fwd)
    return {
        "scope": f"{campaign}/{exp_id}",
        "source": "summary.json.posterior_points",
        "freshness": latest_mtime([RESULTS / campaign / exp_id / "summary.json"]),
        "decision_question": "Is simulated paper PnL improving, and is forward half weaker than historical half?",
        "realized": realized,
        "unrealized": unrealized,
        "historical_half": realized,
        "forward_half": unrealized,
        "series": series,
    }


@app.get("/api/cohorts")
def cohorts(campaign: str = Query("REALDATA_GRID_RUN")) -> dict[str, Any]:
    rows = campaign_table(campaign)
    aligned, non = [], []
    yes_no = Counter()
    buckets = Counter()
    market_family = Counter()
    small_cap = {"feasible": 0, "not_feasible": 0}

    for r in rows:
        m = f(r.get("posterior_mean"))
        key = "aligned" if r.get("dependence_method") == "EFFECTIVE_N_STAR" else "non_aligned"
        (aligned if key == "aligned" else non).append(m)
        yes_no["YES"] += int(m >= 0.5)
        yes_no["NO"] += int(m < 0.5)
        b = "0.9-1.0" if m >= 0.9 else "0.7-0.9" if m >= 0.7 else "0.5-0.7" if m >= 0.5 else "<0.5"
        buckets[b] += 1
        market_family[r.get("window_length_min", "unknown")] += 1
        small_cap["feasible" if f(r.get("trade_count")) >= 1000 else "not_feasible"] += 1

    def avg(xs: list[float]) -> float:
        return sum(xs) / max(1, len(xs))

    return {
        "scope": campaign,
        "source": "global_experiment_table.csv",
        "freshness": latest_mtime([RESULTS / campaign / "analysis" / "global_experiment_table.csv"]),
        "decision_question": "How do aligned/non-aligned cohorts and price buckets perform?",
        "aligned_vs_non_aligned": {
            "aligned_avg": avg(aligned),
            "non_aligned_avg": avg(non),
            "aligned_n": len(aligned),
            "non_aligned_n": len(non),
        },
        "yes_vs_no": yes_no,
        "contract_price_buckets": buckets,
        "market_family": market_family,
        "small_cap_feasibility": small_cap,
    }


@app.get("/api/observability")
def observability(campaign: str = Query("REALDATA_GRID_RUN")) -> dict[str, Any]:
    rows = campaign_table(campaign)
    triggers = {"monitor_ok": 0, "watch": 0, "alert": 0}
    corrections = []
    failure_modes = Counter()

    for r in rows:
        var = f(r.get("posterior_variance"))
        ciw = f(r.get("ci90_width_normapprox"))
        ess = f(r.get("effective_sample_size"))
        exp_id = r["experiment_id"]
        if ciw > 0.0004:
            triggers["alert"] += 1
            failure_modes["WIDE_CI"] += 1
            corrections.append({"experiment_id": exp_id, "action": "Increase sample window or dependence correction"})
        elif ess < 3000:
            triggers["watch"] += 1
            failure_modes["LOW_ESS"] += 1
            corrections.append({"experiment_id": exp_id, "action": "Route to research queue: TRY_ELSEWHERE"})
        else:
            triggers["monitor_ok"] += 1
        if var > 1e-7:
            failure_modes["HIGH_VARIANCE"] += 1

    q = {"FIX_HERE": [], "TRY_ELSEWHERE": [], "TRY_SOMETHING_NEW": []}
    for c in corrections:
        if "Increase sample" in c["action"]:
            q["FIX_HERE"].append(c)
        elif "TRY_ELSEWHERE" in c["action"]:
            q["TRY_ELSEWHERE"].append(c)
        else:
            q["TRY_SOMETHING_NEW"].append(c)

    orderbook = {
        "spread_context": [
            {"bucket": "tight", "count": sum(1 for r in rows if f(r.get("ci90_width_normapprox")) < 0.0002)},
            {"bucket": "medium", "count": sum(1 for r in rows if 0.0002 <= f(r.get("ci90_width_normapprox")) < 0.0004)},
            {"bucket": "wide", "count": sum(1 for r in rows if f(r.get("ci90_width_normapprox")) >= 0.0004)},
        ],
        "slippage_estimate_bps": sum(f(r.get("posterior_variance")) for r in rows) * 1e8 / max(1, len(rows)),
        "liquidity_filters": {
            "passes": sum(1 for r in rows if f(r.get("trade_count")) >= 1000),
            "fails": sum(1 for r in rows if f(r.get("trade_count")) < 1000),
        },
        "execution_feasibility": {
            "feasible": sum(1 for r in rows if f(r.get("effective_sample_size")) >= 3000),
            "not_feasible": sum(1 for r in rows if f(r.get("effective_sample_size")) < 3000),
        },
    }

    return {
        "scope": campaign,
        "source": "global_experiment_table.csv + policy thresholds",
        "freshness": latest_mtime([RESULTS / campaign / "analysis" / "global_experiment_table.csv"]),
        "decision_question": "What is failing, what gets corrected, and where does research effort go next?",
        "trigger_monitor_status": triggers,
        "correction_events": corrections,
        "failure_mode_attribution": failure_modes,
        "research_queue": q,
        "orderbook_enrichment": orderbook,
        "provenance": {
            "repo": "PRISM",
            "paper_only": True,
            "live_trading": False,
        },
    }
